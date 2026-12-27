from django.contrib import messages
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme

from django.contrib.auth.models import User
from django.db import transaction
from dashboard.decorators import get_user_role
from dashboard.forms import CustomPasswordChangeForm, StudentLoginForm, TeacherLoginForm, TeacherRegisterForm
from dashboard.models import AcademicYear, School, Student, Teacher
from dashboard.translations import LANG_COOKIE_NAME, get_current_language, translate


def landing_view(request):
    if request.user.is_authenticated:
        return post_login_redirect(request)
    school = School.objects.first()
    active_year = AcademicYear.objects.filter(is_active=True).first()
    return render(request, 'auth/landing.html', {
        'school': school,
        'active_year': active_year,
    })


def post_login_redirect(request):
    role = get_user_role(request.user)
    if role == 'teacher':
        return redirect('teacher_dashboard')
    if role == 'student':
        return redirect('student_dashboard')
    return redirect('landing')


def set_language_view(request):
    new_lang = (request.POST.get('lang') or request.GET.get('lang') or 'mr').strip().lower()
    if new_lang not in ('mr', 'en'):
        new_lang = 'mr'
    request.session['lang'] = new_lang

    if request.user.is_authenticated:
        if hasattr(request.user, 'teacher_profile'):
            request.user.teacher_profile.preferred_language = new_lang
            request.user.teacher_profile.save(update_fields=['preferred_language'])
        elif hasattr(request.user, 'student_profile'):
            request.user.student_profile.preferred_language = new_lang
            request.user.student_profile.save(update_fields=['preferred_language'])

    next_url = request.POST.get('next') or request.GET.get('next') or request.META.get('HTTP_REFERER') or '/'
    if not url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
        next_url = '/'

    response = redirect(next_url)
    response.set_cookie(LANG_COOKIE_NAME, new_lang, max_age=60 * 60 * 24 * 365, samesite='Lax')
    return response


def student_login_view(request):
    if request.user.is_authenticated:
        return post_login_redirect(request)

    lang = get_current_language(request)
    form = StudentLoginForm(request.POST or None, lang=lang)
    years_count = AcademicYear.objects.count()

    if request.method == 'POST' and form.is_valid():
        roll_number = form.cleaned_data['roll_number']
        class_name = (form.cleaned_data.get('class_name') or '10').strip()
        academic_year = form.cleaned_data.get('academic_year') or AcademicYear.objects.filter(is_active=True).first()
        password = form.cleaned_data['password']

        student_qs = Student.objects.select_related('user').filter(
            roll_number=roll_number,
            is_active=True,
        )
        if academic_year:
            student_qs = student_qs.filter(academic_year=academic_year)
        if class_name:
            student_qs = student_qs.filter(class_name=class_name)

        student = student_qs.first()
        user = None
        if student:
            user = authenticate(request, username=student.user.username, password=password)

        if user is not None and hasattr(user, 'student_profile'):
            login(request, user)
            # Keep current UI language synced
            request.session['lang'] = lang
            messages.success(request, translate('msg_login_success', lang))
            return redirect('student_dashboard')

        messages.error(request, translate('msg_login_invalid_student', lang))

    return render(request, 'auth/student_login.html', {
        'form': form,
        'show_year_selector': years_count > 1,
    })


def teacher_login_view(request):
    if request.user.is_authenticated and get_user_role(request.user) == 'teacher':
        next_url = (request.GET.get('next') or '').strip()
        if next_url and url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
            return redirect(next_url)
        return redirect('teacher_dashboard')

    lang = get_current_language(request)
    form = TeacherLoginForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        raw_username = form.cleaned_data['username'].strip()
        password = form.cleaned_data['password']
        # Allow case-insensitive username matching (e.g. Teacher1 / teacher1)
        from django.contrib.auth.models import User as AuthUser
        matched_user = AuthUser.objects.filter(username__iexact=raw_username).first()
        auth_username = matched_user.username if matched_user else raw_username
        user = authenticate(request, username=auth_username, password=password)

        if user is not None and (hasattr(user, 'teacher_profile') or user.is_superuser):
            login(request, user)
            request.session['lang'] = lang
            messages.success(request, translate('msg_login_success', lang))
            next_url = (request.POST.get('next') or request.GET.get('next') or '').strip()
            if next_url and url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
                return redirect(next_url)
            return redirect('teacher_dashboard')

        messages.error(request, translate('msg_login_invalid_teacher', lang))

    return render(request, 'auth/teacher_login.html', {'form': form})


def teacher_register_view(request):
    lang = get_current_language(request)
    form = TeacherRegisterForm(request.POST or None, lang=lang)
    next_url = (request.POST.get('next') or request.GET.get('next') or '').strip()

    if request.method == 'POST' and form.is_valid():
        school = School.objects.first()
        if not school:
            school = School.objects.create(
                code='MH-SSC-101',
                name_en='Dharmaveer Sambhaji Vidyalay',
                name_mr='धर्मवीर संभाजी विद्यालय',
            )
        full_name = form.cleaned_data['full_name'].strip()
        full_name_mr = (form.cleaned_data.get('full_name_mr') or '').strip() or full_name
        username = form.cleaned_data['username']
        password = form.cleaned_data['password']

        with transaction.atomic():
            user = User.objects.create_user(
                username=username,
                password=password,
                first_name=full_name[:30],
            )
            Teacher.objects.create(
                user=user,
                school=school,
                employee_code=f'TCH-{user.id:04d}',
                full_name_en=full_name,
                full_name_mr=full_name_mr,
                designation_en='Subject Teacher',
                designation_mr='विषय शिक्षक',
                preferred_language=lang,
            )

        login(request, user)
        request.session['lang'] = lang
        request.session['live_teacher_name'] = full_name_mr if lang == 'mr' else full_name
        messages.success(request, translate('msg_teacher_registered', lang))
        if next_url and url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
            return redirect(next_url)
        return redirect('live_marks')

    return render(request, 'auth/teacher_register.html', {'form': form, 'next_url': next_url})


def logout_view(request):
    lang = get_current_language(request)
    logout(request)
    request.session['lang'] = lang
    messages.info(request, translate('msg_logged_out', lang))
    return redirect('landing')


@login_required
def change_password_view(request):
    lang = get_current_language(request)
    form = CustomPasswordChangeForm(request.user, request.POST or None, lang=lang)
    if request.method == 'POST' and form.is_valid():
        request.user.set_password(form.cleaned_data['new_password'])
        request.user.save()
        update_session_auth_hash(request, request.user)
        messages.success(request, translate('msg_password_changed', lang))
        return post_login_redirect(request)

    return render(request, 'auth/change_password.html', {'form': form})
