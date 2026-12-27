import json
from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.contrib.auth.models import User
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.template.loader import render_to_string
from django.utils import timezone

from dashboard.analytics import build_class_analytics, build_student_analytics
from dashboard.decorators import teacher_required
from dashboard.forms import (
    MarksImportForm,
    PracticeTestForm,
    SchoolSettingsForm,
    StudentForm,
    TeacherRemarkForm,
)
from dashboard.models import (
    AcademicYear,
    MarksAuditLog,
    PracticeTest,
    School,
    Student,
    StudentTestResult,
    Subject,
    SubjectMarks,
    TeacherRemarks,
    TestSubjectConfig,
)
from dashboard.pdf_export import (
    build_bar_chart_svg,
    build_line_chart_svg,
    render_html_to_pdf_bytes,
)
from dashboard.spreadsheet import (
    build_marks_template_data,
    generate_csv_bytes,
    generate_xlsx_bytes,
    import_marks_for_test,
)
from dashboard.translations import get_all_for_lang, get_current_language, translate
from dashboard.views.student_views import build_student_report_context


def _get_school_and_year(request):
    school = None
    if hasattr(request.user, 'teacher_profile'):
        school = request.user.teacher_profile.school
    if not school:
        school = School.objects.first()
    year = AcademicYear.objects.filter(is_active=True).first() or AcademicYear.objects.first()
    return school, year


@teacher_required
def teacher_dashboard_view(request):
    lang = get_current_language(request)
    school, active_year = _get_school_and_year(request)
    if not school or not active_year:
        messages.warning(request, 'Please run seed_data or configure School and Academic Year in Admin.')
        return render(request, 'teacher/dashboard.html', {'no_setup': True})

    division = request.GET.get('division', '').strip().upper() or None
    q = request.GET.get('q', '').strip()
    status_filter = request.GET.get('filter', '').strip()
    sort = request.GET.get('sort', 'roll_asc').strip()

    analytics = build_class_analytics(school, active_year, lang=lang, division=division)
    rows = analytics['student_rows']

    # Filter rows
    if q:
        q_low = q.lower()
        rows = [
            r for r in rows
            if q_low in str(r['roll_number']).lower()
            or q_low in (r['student'].full_name or '').lower()
            or q_low in (r['student'].full_name_mr or '').lower()
            or q_low in (r['student'].student_code or '').lower()
        ]

    if status_filter == 'below_target':
        rows = [r for r in rows if r['below_target']]
    elif status_filter == 'needs_support':
        rows = [r for r in rows if r['needs_support']]
    elif status_filter == 'improving':
        rows = [r for r in rows if r['trend_code'] == 'improving']

    # Sort rows
    if sort == 'roll_desc':
        rows.sort(key=lambda r: r['roll_number'], reverse=True)
    elif sort == 'name_asc':
        rows.sort(key=lambda r: r['name'].lower())
    elif sort == 'avg_desc':
        rows.sort(key=lambda r: r['overall_avg'] if r['overall_avg'] is not None else -1, reverse=True)
    elif sort == 'avg_asc':
        rows.sort(key=lambda r: r['overall_avg'] if r['overall_avg'] is not None else 999)
    else:
        rows.sort(key=lambda r: r['roll_number'])

    paginator = Paginator(rows, 15)
    page_obj = paginator.get_page(request.GET.get('page'))

    return render(request, 'teacher/dashboard.html', {
        **analytics,
        'page_obj': page_obj,
        'q': q,
        'status_filter': status_filter,
        'sort': sort,
        'chart_data_json': json.dumps(analytics['chart_data'], ensure_ascii=False),
    })


@teacher_required
def school_overview_view(request):
    lang = get_current_language(request)
    school, active_year = _get_school_and_year(request)
    analytics = build_class_analytics(school, active_year, lang=lang)
    return render(request, 'teacher/overview.html', {
        **analytics,
        'chart_data_json': json.dumps(analytics['chart_data'], ensure_ascii=False),
    })


# -------------------------
# Student Management CRUD
# -------------------------

@teacher_required
def students_list_view(request):
    school, active_year = _get_school_and_year(request)
    qs = Student.objects.filter(school=school, academic_year=active_year).select_related('academic_year', 'school')

    q = request.GET.get('q', '').strip()
    roll = request.GET.get('roll', '').strip()
    name = request.GET.get('name', '').strip()
    division = request.GET.get('division', '').strip().upper()
    sort = request.GET.get('sort', 'roll_asc').strip()

    if q:
        qs = qs.filter(
            Q(full_name__icontains=q)
            | Q(full_name_mr__icontains=q)
            | Q(student_code__icontains=q)
            | Q(roll_number__icontains=q)
        )
    if roll.isdigit():
        qs = qs.filter(roll_number=int(roll))
    if name:
        qs = qs.filter(Q(full_name__icontains=name) | Q(full_name_mr__icontains=name))
    if division:
        qs = qs.filter(division=division)

    sort_map = {
        'roll_asc': 'roll_number',
        'roll_desc': '-roll_number',
        'name_asc': 'full_name',
        'name_desc': '-full_name',
    }
    qs = qs.order_by(sort_map.get(sort, 'roll_number'), 'full_name')

    divisions = list(
        Student.objects.filter(school=school, academic_year=active_year)
        .values_list('division', flat=True).distinct().order_by('division')
    )

    paginator = Paginator(qs, 20)
    page_obj = paginator.get_page(request.GET.get('page'))

    return render(request, 'teacher/students_list.html', {
        'page_obj': page_obj,
        'divisions': divisions,
        'q': q,
        'roll': roll,
        'name': name,
        'division': division,
        'sort': sort,
        'total_count': qs.count(),
    })


@teacher_required
def student_create_view(request):
    lang = get_current_language(request)
    school, active_year = _get_school_and_year(request)
    form = StudentForm(request.POST or None, lang=lang, is_create=True)
    if request.method == 'POST' and form.is_valid():
        with transaction.atomic():
            student = form.save(commit=False)
            yr = student.academic_year or active_year
            sch = student.school or school
            student.academic_year = yr
            student.school = sch

            username = Student.build_username(yr.id, student.class_name, student.roll_number)
            # Ensure unique auth username even if edge case exists
            base_username = username
            suffix = 1
            while User.objects.filter(username=username).exists():
                username = f'{base_username}_{suffix}'
                suffix += 1

            user = User.objects.create_user(
                username=username,
                password=form.cleaned_data['password'],
                first_name=student.full_name[:30],
            )
            student.user = user
            student.student_code = f'STU-{yr.name.split("-")[0]}-{student.roll_number:03d}'
            if Student.objects.filter(student_code=student.student_code).exists():
                student.student_code = f'STU-{yr.id}-{student.class_name}-{student.roll_number:03d}'
            student.save()

            # Pre-initialize pending results for active tests
            for test in PracticeTest.objects.filter(school=sch, academic_year=yr):
                StudentTestResult.objects.get_or_create(
                    student=student,
                    practice_test=test,
                    defaults={'max_total': test.total_max_marks, 'is_locked': test.is_locked},
                )

        messages.success(request, translate('msg_student_added', lang))
        return redirect('students_list')

    return render(request, 'teacher/student_form.html', {'form': form, 'is_create': True})


@teacher_required
def student_edit_view(request, student_id):
    lang = get_current_language(request)
    student = get_object_or_404(Student.objects.select_related('user'), pk=student_id)
    form = StudentForm(request.POST or None, instance=student, lang=lang, is_create=False)
    if request.method == 'POST' and form.is_valid():
        with transaction.atomic():
            updated = form.save(commit=False)
            new_username = Student.build_username(updated.academic_year_id, updated.class_name, updated.roll_number)
            if updated.user.username != new_username and not User.objects.filter(username=new_username).exists():
                updated.user.username = new_username
            updated.user.first_name = updated.full_name[:30]
            new_pw = form.cleaned_data.get('password')
            if new_pw:
                updated.user.set_password(new_pw)
            updated.user.save()
            updated.save()
        messages.success(request, translate('msg_student_updated', lang))
        return redirect('students_list')

    return render(request, 'teacher/student_form.html', {
        'form': form,
        'student': student,
        'is_create': False,
    })


@teacher_required
def student_delete_view(request, student_id):
    lang = get_current_language(request)
    student = get_object_or_404(Student.objects.select_related('user'), pk=student_id)
    if request.method == 'POST':
        user = student.user
        student.delete()
        user.delete()
        messages.success(request, translate('msg_student_deleted', lang))
        return redirect('students_list')
    return redirect('students_list')


@teacher_required
def teacher_student_detail_view(request, student_id):
    lang = get_current_language(request)
    student = get_object_or_404(Student, pk=student_id)
    analytics = build_student_analytics(student, lang=lang)
    remark_form = TeacherRemarkForm(student=student)
    return render(request, 'teacher/student_detail.html', {
        **analytics,
        'remark_form': remark_form,
        'chart_data_json': json.dumps(analytics['chart_data'], ensure_ascii=False),
        'is_teacher_view': True,
    })


@teacher_required
def save_remark_view(request, student_id):
    lang = get_current_language(request)
    student = get_object_or_404(Student, pk=student_id)
    if request.method == 'POST':
        form = TeacherRemarkForm(request.POST, student=student)
        if form.is_valid():
            test = form.cleaned_data.get('practice_test')
            teacher = getattr(request.user, 'teacher_profile', None)
            remark, _ = TeacherRemarks.objects.update_or_create(
                student=student,
                practice_test=test,
                defaults={
                    'teacher': teacher,
                    'remark_mr': form.cleaned_data.get('remark_mr', '').strip(),
                    'remark_en': form.cleaned_data.get('remark_en', '').strip(),
                },
            )
            messages.success(request, translate('msg_remark_saved', lang))
    return redirect('teacher_student_detail', student_id=student.id)


@teacher_required
def teacher_student_report_preview_view(request, student_id):
    lang = get_current_language(request)
    student = get_object_or_404(Student, pk=student_id)
    ctx = build_student_report_context(student, lang=lang)
    return render(request, 'reports/student_report.html', ctx)


@teacher_required
def teacher_student_report_pdf_view(request, student_id):
    lang = get_current_language(request)
    student = get_object_or_404(Student, pk=student_id)
    ctx = build_student_report_context(student, lang=lang)
    ctx['is_pdf'] = True
    html = render_to_string('reports/student_report.html', ctx, request=request)
    pdf_bytes = render_html_to_pdf_bytes(html)
    if pdf_bytes:
        filename = f'SSC_Report_Roll_{student.roll_number}_{student.academic_year.name}.pdf'
        response = HttpResponse(pdf_bytes, content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        return response
    messages.warning(request, translate('err_pdf_unavailable', lang))
    return redirect('teacher_student_report_preview', student_id=student.id)


# -------------------------
# Practice Test Management
# -------------------------

@teacher_required
def tests_list_view(request):
    lang = get_current_language(request)
    school, active_year = _get_school_and_year(request)
    analytics = build_class_analytics(school, active_year, lang=lang)
    return render(request, 'teacher/tests_list.html', {
        'test_completion_rows': analytics['test_completion_rows'],
        'total_students': analytics['total_students'],
    })


def _save_subject_configs_from_post(request, practice_test, subjects):
    changed = False
    for subj in subjects:
        raw_max = request.POST.get(f'max_{subj.id}', '').strip()
        raw_pass = request.POST.get(f'pass_{subj.id}', '').strip()
        try:
            max_val = Decimal(raw_max) if raw_max else subj.default_max_marks
            pass_val = Decimal(raw_pass) if raw_pass else subj.default_passing_marks
        except InvalidOperation:
            continue
        if max_val < Decimal('1'):
            max_val = Decimal('1')
        if pass_val < Decimal('0'):
            pass_val = Decimal('0')
        if pass_val > max_val:
            pass_val = max_val

        cfg, created = TestSubjectConfig.objects.update_or_create(
            practice_test=practice_test,
            subject=subj,
            defaults={'max_marks': max_val, 'passing_marks': pass_val},
        )
        # Keep existing SubjectMarks max_marks aligned
        updated = SubjectMarks.objects.filter(
            result__practice_test=practice_test, subject=subj
        ).exclude(max_marks=max_val).update(max_marks=max_val)
        if created or updated:
            changed = True
    if changed:
        for res in practice_test.student_results.all():
            res.recalculate(save=True)


@teacher_required
def test_create_view(request):
    lang = get_current_language(request)
    school, active_year = _get_school_and_year(request)
    subjects = list(Subject.objects.all().order_by('display_order', 'id'))
    last_test = PracticeTest.objects.filter(school=school, academic_year=active_year).order_by('-test_number').first()
    next_num = (last_test.test_number + 1) if last_test else 1

    initial = {
        'test_number': next_num,
        'title_en': f'Practice Test {next_num}',
        'title_mr': f'सराव चाचणी {next_num}',
        'academic_year': active_year,
        'is_optional': next_num >= 7,
    }
    form = PracticeTestForm(request.POST or None, initial=initial)

    if request.method == 'POST' and form.is_valid():
        with transaction.atomic():
            test = form.save(commit=False)
            test.school = school
            test.save()
            _save_subject_configs_from_post(request, test, subjects)
            # Ensure pending result placeholders for active students
            for st in Student.objects.filter(school=school, academic_year=test.academic_year, is_active=True):
                StudentTestResult.objects.get_or_create(
                    student=st, practice_test=test,
                    defaults={'max_total': test.total_max_marks, 'is_locked': test.is_locked},
                )
        messages.success(request, translate('msg_test_saved', lang))
        return redirect('tests_list')

    subject_configs = [
        {'subject': s, 'max_marks': s.default_max_marks, 'passing_marks': s.default_passing_marks}
        for s in subjects
    ]
    return render(request, 'teacher/test_form.html', {
        'form': form,
        'subject_configs': subject_configs,
        'is_create': True,
    })


@teacher_required
def test_edit_view(request, test_id):
    lang = get_current_language(request)
    test = get_object_or_404(PracticeTest, pk=test_id)
    subjects = list(Subject.objects.all().order_by('display_order', 'id'))
    config_map = test.get_subject_config_map()
    form = PracticeTestForm(request.POST or None, instance=test)

    if request.method == 'POST' and form.is_valid():
        with transaction.atomic():
            updated_test = form.save()
            _save_subject_configs_from_post(request, updated_test, subjects)
        messages.success(request, translate('msg_test_saved', lang))
        return redirect('tests_list')

    subject_configs = [
        {
            'subject': s,
            'max_marks': config_map[s.id].max_marks,
            'passing_marks': config_map[s.id].passing_marks,
        }
        for s in subjects
    ]
    return render(request, 'teacher/test_form.html', {
        'form': form,
        'test': test,
        'subject_configs': subject_configs,
        'is_create': False,
    })


@teacher_required
def test_lock_view(request, test_id):
    lang = get_current_language(request)
    test = get_object_or_404(PracticeTest, pk=test_id)
    if request.method == 'POST':
        test.lock(request.user)
        MarksAuditLog.objects.create(
            practice_test=test,
            action='lock',
            changed_by=request.user,
            note=f'{test.title_en} locked after verification.',
        )
        messages.success(request, translate('msg_test_locked', lang))
    return redirect(request.POST.get('next') or 'tests_list')


@teacher_required
def test_reopen_view(request, test_id):
    lang = get_current_language(request)
    test = get_object_or_404(PracticeTest, pk=test_id)
    if request.method == 'POST':
        test.reopen()
        MarksAuditLog.objects.create(
            practice_test=test,
            action='reopen',
            changed_by=request.user,
            note=f'{test.title_en} reopened for correction.',
        )
        messages.info(request, translate('msg_test_reopened', lang))
    return redirect(request.POST.get('next') or 'tests_list')


# -------------------------
# Marks Entry & Import
# -------------------------

@teacher_required
def marks_entry_redirect_view(request):
    school, active_year = _get_school_and_year(request)
    test = (
        PracticeTest.objects.filter(school=school, academic_year=active_year, is_locked=False).order_by('-test_number').first()
        or PracticeTest.objects.filter(school=school, academic_year=active_year).order_by('-test_number').first()
    )
    if test:
        return redirect('marks_entry', test_id=test.id)
    return redirect('tests_list')


@teacher_required
def marks_entry_view(request, test_id):
    lang = get_current_language(request)
    test = get_object_or_404(PracticeTest, pk=test_id)
    all_tests = list(
        PracticeTest.objects.filter(school=test.school, academic_year=test.academic_year).order_by('test_number')
    )
    subjects = list(Subject.objects.all().order_by('display_order', 'id'))
    config_map = test.get_subject_config_map()

    division = request.GET.get('division', '').strip().upper()
    students_qs = Student.objects.filter(
        school=test.school, academic_year=test.academic_year, is_active=True
    ).order_by('roll_number')
    divisions = list(students_qs.values_list('division', flat=True).distinct().order_by('division'))
    if division:
        students_qs = students_qs.filter(division=division)
    students = list(students_qs)

    validation_errors = {}  # (student_id, subject_id) -> msg

    if request.method == 'POST':
        if test.is_locked:
            messages.error(request, translate('msg_marks_locked_error', lang))
            return redirect('marks_entry', test_id=test.id)

        pending_writes = []
        for st in students:
            for subj in subjects:
                field_name = f'm_{st.id}_{subj.id}'
                if field_name not in request.POST:
                    continue
                raw = request.POST.get(field_name, '').strip()
                cfg = config_map[subj.id]

                if raw == '' or raw in ('-', '—'):
                    pending_writes.append((st, subj, cfg, SubjectMarks.STATUS_PENDING, None))
                elif raw.upper() in ('AB', 'ABSENT', 'गैरहजर', 'अनुपस्थित'):
                    pending_writes.append((st, subj, cfg, SubjectMarks.STATUS_ABSENT, None))
                else:
                    try:
                        val = Decimal(raw)
                    except InvalidOperation:
                        validation_errors[(st.id, subj.id)] = translate('err_invalid_number', lang)
                        continue
                    if val < Decimal('0'):
                        validation_errors[(st.id, subj.id)] = translate('err_negative_marks', lang)
                        continue
                    if val > cfg.max_marks:
                        validation_errors[(st.id, subj.id)] = translate(
                            'err_exceed_max', lang, val=f'{val:g}', max=f'{cfg.max_marks:g}'
                        )
                        continue
                    pending_writes.append((st, subj, cfg, SubjectMarks.STATUS_EVALUATED, val.quantize(Decimal('0.01'))))

        if not validation_errors:
            with transaction.atomic():
                touched_results = set()
                for st, subj, cfg, new_status, new_marks in pending_writes:
                    res, _ = StudentTestResult.objects.get_or_create(
                        student=st, practice_test=test,
                        defaults={'max_total': test.total_max_marks, 'is_locked': test.is_locked},
                    )
                    mark_obj = SubjectMarks.objects.filter(result=res, subject=subj).first()
                    if mark_obj:
                        if (
                            mark_obj.status != new_status
                            or mark_obj.marks_obtained != new_marks
                            or mark_obj.max_marks != cfg.max_marks
                        ):
                            old_marks = mark_obj.marks_obtained
                            old_status = mark_obj.status
                            mark_obj.marks_obtained = new_marks
                            mark_obj.max_marks = cfg.max_marks
                            mark_obj.status = new_status
                            mark_obj.entered_by = request.user
                            mark_obj.save()
                            MarksAuditLog.objects.create(
                                subject_mark=mark_obj,
                                student=st,
                                practice_test=test,
                                subject=subj,
                                action='update',
                                old_marks=old_marks,
                                new_marks=new_marks,
                                old_status=old_status,
                                new_status=new_status,
                                changed_by=request.user,
                                note='Manual marks grid update',
                            )
                            touched_results.add(res.id)
                    else:
                        mark_obj = SubjectMarks.objects.create(
                            result=res,
                            subject=subj,
                            marks_obtained=new_marks,
                            max_marks=cfg.max_marks,
                            status=new_status,
                            entered_by=request.user,
                        )
                        if new_status != SubjectMarks.STATUS_PENDING:
                            MarksAuditLog.objects.create(
                                subject_mark=mark_obj,
                                student=st,
                                practice_test=test,
                                subject=subj,
                                action='create',
                                old_marks=None,
                                new_marks=new_marks,
                                old_status='',
                                new_status=new_status,
                                changed_by=request.user,
                                note='Manual marks entry',
                            )
                        touched_results.add(res.id)

                for res_id in touched_results:
                    res = StudentTestResult.objects.get(pk=res_id)
                    res.recalculate(save=True)

            messages.success(request, translate('msg_marks_saved', lang))
            redir = f'{request.path}?division={division}' if division else request.path
            return redirect(redir)
        else:
            messages.error(request, translate('invalid_marks_alert', lang))

    # Build grid rows
    existing_results = {
        r.student_id: r
        for r in StudentTestResult.objects.filter(practice_test=test, student__in=students)
        .prefetch_related('subject_marks')
    }
    grid_rows = []
    for st in students:
        res = existing_results.get(st.id)
        marks_map = {m.subject_id: m for m in res.subject_marks.all()} if res else {}
        cells = []
        for subj in subjects:
            cfg = config_map[subj.id]
            m = marks_map.get(subj.id)
            posted_key = f'm_{st.id}_{subj.id}'
            if request.method == 'POST' and posted_key in request.POST:
                display_val = request.POST.get(posted_key, '').strip()
            elif not m or m.status == SubjectMarks.STATUS_PENDING:
                display_val = ''
            elif m.status == SubjectMarks.STATUS_ABSENT:
                display_val = 'AB'
            else:
                mv = m.marks_obtained
                display_val = str(int(mv)) if mv == int(mv) else f'{mv:.2f}'.rstrip('0').rstrip('.')
            cells.append({
                'subject': subj,
                'field_name': posted_key,
                'max_marks': float(cfg.max_marks),
                'max_display': int(cfg.max_marks) if cfg.max_marks == int(cfg.max_marks) else float(cfg.max_marks),
                'value': display_val,
                'status': m.status if m else 'pending',
                'error': validation_errors.get((st.id, subj.id)),
            })
        grid_rows.append({'student': st, 'result': res, 'cells': cells})

    subject_headers = [
        {
            'subject': s,
            'max_marks': config_map[s.id].max_marks,
        }
        for s in subjects
    ]

    return render(request, 'teacher/marks_entry.html', {
        'test': test,
        'all_tests': all_tests,
        'subject_headers': subject_headers,
        'grid_rows': grid_rows,
        'divisions': divisions,
        'division': division,
        'total_max_marks': test.total_max_marks,
    })


@teacher_required
def marks_import_view(request, test_id):
    lang = get_current_language(request)
    test = get_object_or_404(PracticeTest, pk=test_id)
    all_tests = list(
        PracticeTest.objects.filter(school=test.school, academic_year=test.academic_year).order_by('test_number')
    )
    form = MarksImportForm(request.POST or None, request.FILES or None)
    summary = None

    if request.method == 'POST':
        if test.is_locked:
            messages.error(request, translate('msg_marks_locked_error', lang))
            return redirect('marks_import', test_id=test.id)
        if form.is_valid():
            uploaded = form.cleaned_data['file']
            fname = (uploaded.name or '').lower()
            if not (fname.endswith('.csv') or fname.endswith('.xlsx')):
                messages.error(request, translate('msg_import_invalid_file', lang))
            else:
                try:
                    summary = import_marks_for_test(test, uploaded, request.user)
                    if summary['updated'] > 0:
                        messages.success(request, translate('msg_import_done', lang))
                except Exception as exc:
                    summary = {'updated': 0, 'errors': [str(exc)], 'students_affected': 0}

    return render(request, 'teacher/marks_import.html', {
        'test': test,
        'all_tests': all_tests,
        'form': form,
        'summary': summary,
    })


@teacher_required
def marks_template_download_view(request, test_id, fmt='xlsx'):
    test = get_object_or_404(PracticeTest, pk=test_id)
    headers, rows = build_marks_template_data(test)
    if fmt == 'csv':
        data = generate_csv_bytes(headers, rows)
        resp = HttpResponse(data, content_type='text/csv; charset=utf-8')
        resp['Content-Disposition'] = f'attachment; filename="marks_template_test_{test.test_number}.csv"'
        return resp
    data = generate_xlsx_bytes(f'Test_{test.test_number}', headers, rows)
    resp = HttpResponse(
        data,
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
    )
    resp['Content-Disposition'] = f'attachment; filename="marks_template_test_{test.test_number}.xlsx"'
    return resp


# -------------------------
# Class Exports & Reports
# -------------------------

def _build_class_export_table(analytics, lang='mr'):
    headers = [
        translate('roll_number', lang),
        translate('student_name', lang),
    ]
    for test in analytics['tests']:
        headers.append(f"{test.get_title(lang)} (%)")
    headers.extend([
        translate('overall_average', lang) + ' (%)',
        translate('trend', lang),
    ])

    rows = []
    for r in analytics['student_rows']:
        line = [r['roll_number'], r['name']]
        for cell in r['test_cells']:
            if cell['status'] == 'evaluated' and cell['pct'] is not None:
                line.append(round(cell['pct'], 1))
            elif cell['status'] == 'absent':
                line.append(translate('status_ab_short', lang))
            else:
                line.append('')
        line.append(round(r['overall_avg'], 1) if r['overall_avg'] is not None else '')
        line.append(translate(f"trend_{r['trend_code']}", lang))
        rows.append(line)
    return headers, rows


@teacher_required
def export_class_excel_view(request):
    lang = get_current_language(request)
    school, active_year = _get_school_and_year(request)
    division = request.GET.get('division', '').strip().upper() or None
    analytics = build_class_analytics(school, active_year, lang=lang, division=division)
    headers, rows = _build_class_export_table(analytics, lang=lang)
    data = generate_xlsx_bytes('Class_Results', headers, rows)
    div_suffix = f'_Div_{division}' if division else ''
    resp = HttpResponse(
        data,
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
    )
    resp['Content-Disposition'] = f'attachment; filename="SSC_Class_Results{div_suffix}_{active_year.name}.xlsx"'
    return resp


@teacher_required
def export_class_csv_view(request):
    lang = get_current_language(request)
    school, active_year = _get_school_and_year(request)
    division = request.GET.get('division', '').strip().upper() or None
    analytics = build_class_analytics(school, active_year, lang=lang, division=division)
    headers, rows = _build_class_export_table(analytics, lang=lang)
    data = generate_csv_bytes(headers, rows)
    div_suffix = f'_Div_{division}' if division else ''
    resp = HttpResponse(data, content_type='text/csv; charset=utf-8')
    resp['Content-Disposition'] = f'attachment; filename="SSC_Class_Results{div_suffix}_{active_year.name}.csv"'
    return resp


def _build_class_report_context(request):
    lang = get_current_language(request)
    school, active_year = _get_school_and_year(request)
    division = request.GET.get('division', '').strip().upper() or None
    analytics = build_class_analytics(school, active_year, lang=lang, division=division)
    cd = analytics['chart_data']
    line_svg = build_line_chart_svg(cd['testLabels'], cd['testAverages'], target_pct=analytics['target_pct'])
    bar_svg = build_bar_chart_svg(cd['subjectLabels'], cd['subjectAverages'], target_pct=analytics['target_pct'])
    return {
        **analytics,
        'school': school,
        'academic_year': active_year,
        'lang': lang,
        't': get_all_for_lang(lang),
        'line_svg': line_svg,
        'bar_svg': bar_svg,
        'generated_at': timezone.localtime(timezone.now()),
        'is_pdf': False,
    }


@teacher_required
def class_report_preview_view(request):
    ctx = _build_class_report_context(request)
    return render(request, 'reports/class_report.html', ctx)


@teacher_required
def class_report_pdf_view(request):
    lang = get_current_language(request)
    ctx = _build_class_report_context(request)
    ctx['is_pdf'] = True
    html = render_to_string('reports/class_report.html', ctx, request=request)
    pdf_bytes = render_html_to_pdf_bytes(html)
    if pdf_bytes:
        yr_name = ctx['academic_year'].name if ctx['academic_year'] else 'report'
        div_suffix = f"_Div_{ctx['selected_division']}" if ctx['selected_division'] else ''
        resp = HttpResponse(pdf_bytes, content_type='application/pdf')
        resp['Content-Disposition'] = f'attachment; filename="SSC_Class_Report{div_suffix}_{yr_name}.pdf"'
        return resp
    messages.warning(request, translate('err_pdf_unavailable', lang))
    return redirect('class_report_preview')


# -------------------------
# Audit Trail & Settings
# -------------------------

@teacher_required
def audit_log_view(request):
    action = request.GET.get('action', '').strip()
    test_id = request.GET.get('test', '').strip()
    q = request.GET.get('q', '').strip()

    logs_qs = MarksAuditLog.objects.select_related(
        'student', 'practice_test', 'subject', 'changed_by'
    ).order_by('-created_at')

    if action:
        logs_qs = logs_qs.filter(action=action)
    if test_id.isdigit():
        logs_qs = logs_qs.filter(practice_test_id=int(test_id))
    if q:
        logs_qs = logs_qs.filter(
            Q(student__full_name__icontains=q)
            | Q(student__full_name_mr__icontains=q)
            | Q(note__icontains=q)
        )

    paginator = Paginator(logs_qs, 30)
    page_obj = paginator.get_page(request.GET.get('page'))
    tests = PracticeTest.objects.all().order_by('test_number')

    return render(request, 'teacher/audit_log.html', {
        'page_obj': page_obj,
        'tests': tests,
        'action': action,
        'test_id': test_id,
        'q': q,
    })


@teacher_required
def school_settings_view(request):
    lang = get_current_language(request)
    school, active_year = _get_school_and_year(request)
    form = SchoolSettingsForm(request.POST or None, instance=school)
    academic_years = AcademicYear.objects.all().order_by('-name')

    if request.method == 'POST' and form.is_valid():
        form.save()
        new_yr_id = request.POST.get('active_year_id', '').strip()
        if new_yr_id.isdigit():
            yr = AcademicYear.objects.filter(pk=int(new_yr_id)).first()
            if yr:
                yr.is_active = True
                yr.save()
        messages.success(request, translate('msg_settings_saved', lang))
        return redirect('school_settings')

    return render(request, 'teacher/school_settings.html', {
        'form': form,
        'school': school,
        'academic_years': academic_years,
        'active_year': active_year,
    })
