import csv
import io
import json
from decimal import Decimal, InvalidOperation

from django.contrib.auth.models import User
from django.db import transaction
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, render
from django.utils import timezone
from django.utils.dateparse import parse_datetime
from django.views.decorators.http import require_GET, require_POST

from dashboard.decorators import teacher_required
from dashboard.models import (
    AcademicYear,
    MarksAuditLog,
    PracticeTest,
    School,
    Student,
    StudentTestResult,
    Subject,
    SubjectMarks,
)
from dashboard.translations import get_current_language, translate


def _get_school_and_year(request):
    school = None
    if hasattr(request.user, 'teacher_profile'):
        school = request.user.teacher_profile.school
    if not school:
        school = School.objects.first()
    year = AcademicYear.objects.filter(is_active=True).first() or AcademicYear.objects.first()
    return school, year


def _get_teacher_display_name(request, lang='mr'):
    session_name = (request.session.get('live_teacher_name') or '').strip()
    if session_name:
        return session_name
    if hasattr(request.user, 'teacher_profile'):
        nm = (request.user.teacher_profile.get_name(lang) or '').strip()
        if nm.lower() in ('', 'admin', 'class teacher', 'teacher', 'प्रशासक', 'वर्ग शिक्षक', 'शिक्षक'):
            return ''
        return nm
    fallback = (request.user.get_full_name() or '').strip()
    return fallback


def _fmt_num(val):
    if val is None:
        return ''
    d = Decimal(str(val))
    if d == d.to_integral_value():
        return str(int(d))
    return f'{d:.2f}'.rstrip('0').rstrip('.')


def _parse_json_body(request):
    try:
        if request.content_type and 'application/json' in request.content_type:
            return json.loads(request.body.decode('utf-8') or '{}')
    except (ValueError, UnicodeDecodeError):
        return {}
    return request.POST.dict()


def _serialize_mark(m, max_marks):
    if not m or m.status == SubjectMarks.STATUS_PENDING:
        return {
            'value': '',
            'status': SubjectMarks.STATUS_PENDING,
            'max_marks': float(max_marks),
            'updated_by': '',
            'updated_at': '',
            'updated_time': '',
        }
    local_dt = timezone.localtime(m.updated_at) if m.updated_at else None
    entered_by = m.entered_by_name or (m.entered_by.get_full_name() or m.entered_by.username if m.entered_by else '')
    if m.status == SubjectMarks.STATUS_ABSENT:
        return {
            'value': 'AB',
            'status': SubjectMarks.STATUS_ABSENT,
            'max_marks': float(max_marks),
            'updated_by': entered_by,
            'updated_at': m.updated_at.isoformat() if m.updated_at else '',
            'updated_time': local_dt.strftime('%H:%M:%S') if local_dt else '',
        }
    return {
        'value': _fmt_num(m.marks_obtained),
        'status': SubjectMarks.STATUS_EVALUATED,
        'max_marks': float(max_marks),
        'updated_by': entered_by,
        'updated_at': m.updated_at.isoformat() if m.updated_at else '',
        'updated_time': local_dt.strftime('%H:%M:%S') if local_dt else '',
    }


def _compute_live_stats(students, results_map, config_map, selected_subject=None):
    total_students = len(students)
    evaluated_count = 0
    absent_count = 0
    partial_count = 0
    pending_count = 0
    pct_values = []
    mark_values = []
    pass_count = 0
    buckets = [0, 0, 0, 0, 0]  # 0-34, 35-44, 45-59, 60-74, 75-100

    for st in students:
        res = results_map.get(st.id)
        if selected_subject is not None:
            cfg = config_map[selected_subject.id]
            m = None
            if res:
                for sm in res.subject_marks.all():
                    if sm.subject_id == selected_subject.id:
                        m = sm
                        break
            if not m or m.status == SubjectMarks.STATUS_PENDING:
                pending_count += 1
            elif m.status == SubjectMarks.STATUS_ABSENT:
                absent_count += 1
            elif m.status == SubjectMarks.STATUS_EVALUATED and m.marks_obtained is not None:
                evaluated_count += 1
                mark_f = float(m.marks_obtained)
                pct_f = (mark_f / float(cfg.max_marks) * 100.0) if cfg.max_marks > 0 else 0.0
                mark_values.append(mark_f)
                pct_values.append(pct_f)
                if m.marks_obtained >= cfg.passing_marks:
                    pass_count += 1
                if pct_f < 35:
                    buckets[0] += 1
                elif pct_f < 45:
                    buckets[1] += 1
                elif pct_f < 60:
                    buckets[2] += 1
                elif pct_f < 75:
                    buckets[3] += 1
                else:
                    buckets[4] += 1
            else:
                pending_count += 1
        else:
            if not res or res.result_status == StudentTestResult.STATUS_PENDING:
                pending_count += 1
            elif res.result_status == StudentTestResult.STATUS_ABSENT:
                absent_count += 1
            elif res.result_status == StudentTestResult.STATUS_PARTIAL:
                partial_count += 1
            elif res.result_status == StudentTestResult.STATUS_EVALUATED:
                evaluated_count += 1
                if res.percentage is not None:
                    pct_f = float(res.percentage)
                    pct_values.append(pct_f)
                    if res.total_obtained is not None:
                        mark_values.append(float(res.total_obtained))
                    if res.passed_all_subjects:
                        pass_count += 1
                    if pct_f < 35:
                        buckets[0] += 1
                    elif pct_f < 45:
                        buckets[1] += 1
                    elif pct_f < 60:
                        buckets[2] += 1
                    elif pct_f < 75:
                        buckets[3] += 1
                    else:
                        buckets[4] += 1

    done_count = evaluated_count + absent_count
    completion_pct = round((done_count / total_students) * 100, 1) if total_students else 0.0
    avg_pct = round(sum(pct_values) / len(pct_values), 1) if pct_values else None
    avg_marks = round(sum(mark_values) / len(mark_values), 1) if mark_values else None
    highest_marks = round(max(mark_values), 1) if mark_values else None
    lowest_marks = round(min(mark_values), 1) if mark_values else None
    highest_pct = round(max(pct_values), 1) if pct_values else None
    lowest_pct = round(min(pct_values), 1) if pct_values else None
    pass_rate = round((pass_count / evaluated_count) * 100, 1) if evaluated_count else None

    return {
        'total_students': total_students,
        'evaluated_count': evaluated_count,
        'absent_count': absent_count,
        'partial_count': partial_count,
        'pending_count': pending_count,
        'done_count': done_count,
        'completion_pct': completion_pct,
        'avg_pct': avg_pct,
        'avg_marks': avg_marks,
        'highest_marks': highest_marks,
        'lowest_marks': lowest_marks,
        'highest_pct': highest_pct,
        'lowest_pct': lowest_pct,
        'pass_count': pass_count,
        'pass_rate': pass_rate,
        'distribution': buckets,
    }


def _get_recent_activity(test, lang='mr', limit=10):
    logs = (
        MarksAuditLog.objects.filter(practice_test=test, action__in=('create', 'update', 'import'))
        .select_related('student', 'subject', 'changed_by')
        .order_by('-created_at')[:limit]
    )
    items = []
    for log in logs:
        local_dt = timezone.localtime(log.created_at)
        actor = log.changed_by_name or (
            log.changed_by.get_full_name() or log.changed_by.username if log.changed_by else ''
        )
        items.append({
            'id': log.id,
            'teacher_name': actor or '—',
            'roll_number': log.student.roll_number if log.student else None,
            'student_name': (
                log.student.get_name(lang) or f'Roll {log.student.roll_number}'
                if log.student else '—'
            ),
            'subject_name': log.subject.get_short_name(lang) if log.subject else '—',
            'value': 'AB' if log.new_status == 'absent' else (_fmt_num(log.new_marks) if log.new_marks is not None else '—'),
            'status': log.new_status,
            'time': local_dt.strftime('%H:%M:%S'),
            'date': local_dt.strftime('%d %b'),
        })
    return items


def _serialize_result_summary(res):
    if not res:
        return {
            'total_obtained': None,
            'total_display': '—',
            'max_total': 0,
            'percentage': None,
            'grade': '',
            'result_status': StudentTestResult.STATUS_PENDING,
        }
    return {
        'total_obtained': float(res.total_obtained) if res.total_obtained is not None else None,
        'total_display': (
            f'{_fmt_num(res.total_obtained)} *'
            if res.result_status == StudentTestResult.STATUS_PARTIAL and res.total_obtained is not None
            else (_fmt_num(res.total_obtained) if res.total_obtained is not None else ('AB' if res.result_status == StudentTestResult.STATUS_ABSENT else '—'))
        ),
        'max_total': float(res.max_total),
        'percentage': float(res.percentage) if res.percentage is not None else None,
        'grade': res.grade,
        'result_status': res.result_status,
    }


def _build_live_payload(test, students, subjects, config_map, lang='mr', selected_subject=None):
    results_map = {
        r.student_id: r
        for r in StudentTestResult.objects.filter(practice_test=test, student__in=students)
        .prefetch_related('subject_marks', 'subject_marks__entered_by')
    }
    target_subjects = [selected_subject] if selected_subject else subjects
    rows = []
    for st in students:
        res = results_map.get(st.id)
        marks_by_subj = {m.subject_id: m for m in res.subject_marks.all()} if res else {}
        marks_payload = {}
        for subj in target_subjects:
            cfg = config_map[subj.id]
            marks_payload[str(subj.id)] = _serialize_mark(marks_by_subj.get(subj.id), cfg.max_marks)
        rows.append({
            'student_id': st.id,
            'roll_number': st.roll_number,
            'full_name': st.full_name,
            'full_name_mr': st.full_name_mr,
            'display_name': st.get_name(lang),
            'division': st.division,
            'class_name': st.class_name,
            'marks': marks_payload,
            'summary': _serialize_result_summary(res),
        })

    stats = _compute_live_stats(students, results_map, config_map, selected_subject=selected_subject)
    return {
        'server_time': timezone.now().isoformat(),
        'test': {
            'id': test.id,
            'title': test.get_title(lang),
            'is_locked': test.is_locked,
            'total_max_marks': float(test.total_max_marks),
        },
        'stats': stats,
        'rows': rows,
        'activity': _get_recent_activity(test, lang=lang),
    }


@teacher_required
def live_marks_view(request):
    lang = get_current_language(request)
    school, active_year = _get_school_and_year(request)
    all_tests = list(
        PracticeTest.objects.filter(school=school, academic_year=active_year).order_by('test_number')
    )
    subjects = list(Subject.objects.all().order_by('display_order', 'id'))

    if not all_tests or not subjects:
        return render(request, 'teacher/live_marks.html', {'no_setup': True})

    # Pick requested test or first unlocked test
    test_id = request.GET.get('test', '').strip()
    test = None
    if test_id.isdigit():
        test = next((t for t in all_tests if t.id == int(test_id)), None)
    if not test:
        test = next((t for t in all_tests if not t.is_locked), all_tests[-1])

    config_map = test.get_subject_config_map()

    # Pick subject mode: single subject id or 'all'
    subj_param = request.GET.get('subject', '').strip()
    if subj_param == 'all':
        selected_subject = None
        mode = 'all'
    elif subj_param.isdigit():
        selected_subject = next((s for s in subjects if s.id == int(subj_param)), subjects[0])
        mode = str(selected_subject.id)
    else:
        selected_subject = subjects[0]
        mode = str(selected_subject.id)

    division = request.GET.get('division', '').strip().upper()
    base_students_qs = Student.objects.filter(
        school=test.school, academic_year=test.academic_year, is_active=True
    ).order_by('roll_number')
    divisions = list(base_students_qs.values_list('division', flat=True).distinct().order_by('division'))
    students = list(base_students_qs.filter(division=division) if division else base_students_qs)

    teacher_name = _get_teacher_display_name(request, lang)
    initial_payload = _build_live_payload(
        test, students, subjects, config_map, lang=lang, selected_subject=selected_subject
    )

    subject_list = [
        {
            'id': s.id,
            'code': s.code,
            'name': s.get_name(lang),
            'short_name': s.get_short_name(lang),
            'max_marks': float(config_map[s.id].max_marks),
            'max_display': _fmt_num(config_map[s.id].max_marks),
            'passing_marks': float(config_map[s.id].passing_marks),
            'passing_display': _fmt_num(config_map[s.id].passing_marks),
        }
        for s in subjects
    ]

    return render(request, 'teacher/live_marks.html', {
        'test': test,
        'all_tests': all_tests,
        'subjects': subject_list,
        'selected_subject': selected_subject,
        'selected_mode': mode,
        'divisions': divisions,
        'division': division,
        'teacher_name': teacher_name,
        'total_student_count': len(students),
        'initial_payload_json': json.dumps(initial_payload, ensure_ascii=False),
        'subjects_json': json.dumps(subject_list, ensure_ascii=False),
        'student_max_roll': max((s.roll_number for s in base_students_qs), default=0),
    })


@teacher_required
@require_POST
def live_marks_save_teacher_name(request):
    lang = get_current_language(request)
    data = _parse_json_body(request)
    name = (data.get('teacher_name') or '').strip()[:150]
    update_profile = str(data.get('update_profile', '')).lower() in ('1', 'true', 'yes')

    if not name:
        return JsonResponse({'ok': False, 'error': translate('live_teacher_name_required', lang)}, status=400)

    request.session['live_teacher_name'] = name
    if update_profile and hasattr(request.user, 'teacher_profile'):
        tp = request.user.teacher_profile
        if lang == 'mr':
            tp.full_name_mr = name
            if not tp.full_name_en:
                tp.full_name_en = name
            tp.save(update_fields=['full_name_mr', 'full_name_en'])
        else:
            tp.full_name_en = name
            tp.save(update_fields=['full_name_en'])

    return JsonResponse({
        'ok': True,
        'teacher_name': name,
        'message': translate('live_teacher_name_saved', lang),
    })


@teacher_required
@require_POST
def live_marks_save_mark(request):
    lang = get_current_language(request)
    data = _parse_json_body(request)

    test_id = data.get('test_id')
    student_id = data.get('student_id')
    subject_id = data.get('subject_id')
    raw = str(data.get('value', '')).strip()
    teacher_name = (data.get('teacher_name') or _get_teacher_display_name(request, lang)).strip()[:150]
    division = (data.get('division') or '').strip().upper()
    stats_subject_id = str(data.get('stats_subject_id', '')).strip()

    if teacher_name:
        request.session['live_teacher_name'] = teacher_name

    test = get_object_or_404(PracticeTest, pk=test_id)
    if test.is_locked:
        return JsonResponse({'ok': False, 'error': translate('msg_marks_locked_error', lang)}, status=403)

    student = get_object_or_404(Student, pk=student_id, school=test.school, academic_year=test.academic_year)
    subject = get_object_or_404(Subject, pk=subject_id)
    config_map = test.get_subject_config_map()
    cfg = config_map[subject.id]

    if raw == '' or raw in ('-', '—'):
        new_status = SubjectMarks.STATUS_PENDING
        new_marks = None
    elif raw.upper() in ('AB', 'ABSENT', 'गैरहजर', 'अनुपस्थित'):
        new_status = SubjectMarks.STATUS_ABSENT
        new_marks = None
    else:
        try:
            val = Decimal(raw)
        except InvalidOperation:
            return JsonResponse({'ok': False, 'error': translate('err_invalid_number', lang)}, status=400)
        if val < Decimal('0'):
            return JsonResponse({'ok': False, 'error': translate('err_negative_marks', lang)}, status=400)
        if val > cfg.max_marks:
            return JsonResponse({
                'ok': False,
                'error': translate('err_exceed_max', lang, val=f'{val:g}', max=f'{cfg.max_marks:g}'),
            }, status=400)
        new_status = SubjectMarks.STATUS_EVALUATED
        new_marks = val.quantize(Decimal('0.01'))

    with transaction.atomic():
        res, _ = StudentTestResult.objects.get_or_create(
            student=student,
            practice_test=test,
            defaults={'max_total': test.total_max_marks, 'is_locked': test.is_locked},
        )
        mark_obj = SubjectMarks.objects.filter(result=res, subject=subject).first()
        changed = False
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
                mark_obj.entered_by_name = teacher_name
                mark_obj.save()
                MarksAuditLog.objects.create(
                    subject_mark=mark_obj,
                    student=student,
                    practice_test=test,
                    subject=subject,
                    action='update',
                    old_marks=old_marks,
                    new_marks=new_marks,
                    old_status=old_status,
                    new_status=new_status,
                    changed_by=request.user,
                    changed_by_name=teacher_name,
                    note=f'Live marks entry by {teacher_name}' if teacher_name else 'Live marks entry',
                )
                changed = True
        else:
            mark_obj = SubjectMarks.objects.create(
                result=res,
                subject=subject,
                marks_obtained=new_marks,
                max_marks=cfg.max_marks,
                status=new_status,
                entered_by=request.user,
                entered_by_name=teacher_name,
            )
            if new_status != SubjectMarks.STATUS_PENDING:
                MarksAuditLog.objects.create(
                    subject_mark=mark_obj,
                    student=student,
                    practice_test=test,
                    subject=subject,
                    action='create',
                    old_marks=None,
                    new_marks=new_marks,
                    old_status='',
                    new_status=new_status,
                    changed_by=request.user,
                    changed_by_name=teacher_name,
                    note=f'Live marks entry by {teacher_name}' if teacher_name else 'Live marks entry',
                )
                changed = True

        res.recalculate(save=True)

    # Compute updated live stats for active view
    students_qs = Student.objects.filter(
        school=test.school, academic_year=test.academic_year, is_active=True
    ).order_by('roll_number')
    if division:
        students_qs = students_qs.filter(division=division)
    students = list(students_qs)
    results_map = {
        r.student_id: r
        for r in StudentTestResult.objects.filter(practice_test=test, student__in=students)
        .prefetch_related('subject_marks')
    }
    stats_subject = None
    if stats_subject_id and stats_subject_id != 'all' and stats_subject_id.isdigit():
        stats_subject = Subject.objects.filter(pk=int(stats_subject_id)).first()

    stats = _compute_live_stats(students, results_map, config_map, selected_subject=stats_subject)

    return JsonResponse({
        'ok': True,
        'changed': changed,
        'student_id': student.id,
        'subject_id': subject.id,
        'mark': _serialize_mark(mark_obj, cfg.max_marks),
        'summary': _serialize_result_summary(res),
        'stats': stats,
        'activity': _get_recent_activity(test, lang=lang),
        'server_time': timezone.now().isoformat(),
    })


@teacher_required
@require_POST
def live_marks_save_student_name(request):
    lang = get_current_language(request)
    data = _parse_json_body(request)
    student_id = data.get('student_id')
    new_name = (data.get('name') or '').strip()[:150]
    if not new_name:
        return JsonResponse({'ok': False, 'error': translate('live_student_name_empty', lang)}, status=400)

    school, active_year = _get_school_and_year(request)
    student = get_object_or_404(Student, pk=student_id, school=school, academic_year=active_year)

    if lang == 'mr':
        student.full_name_mr = new_name
        if not student.full_name or student.full_name.startswith('Student '):
            student.full_name = new_name
        student.save(update_fields=['full_name_mr', 'full_name', 'updated_at'])
    else:
        student.full_name = new_name
        if not student.full_name_mr or student.full_name_mr.startswith('विद्यार्थी '):
            student.full_name_mr = new_name
        student.save(update_fields=['full_name', 'full_name_mr', 'updated_at'])

    return JsonResponse({
        'ok': True,
        'student_id': student.id,
        'display_name': student.get_name(lang),
        'full_name': student.full_name,
        'full_name_mr': student.full_name_mr,
    })


def generate_missing_roll_students(school, academic_year, start_roll=1, end_roll=60, class_name='10', division='A', default_password='student123'):
    """Safely create missing roll-number student records in [start_roll..end_roll] without touching existing students."""
    existing_rolls = set(
        Student.objects.filter(
            academic_year=academic_year,
            class_name=class_name,
        ).values_list('roll_number', flat=True)
    )
    tests = list(PracticeTest.objects.filter(school=school, academic_year=academic_year))
    created = 0

    with transaction.atomic():
        for roll in range(int(start_roll), int(end_roll) + 1):
            if roll in existing_rolls:
                continue
            username = Student.build_username(academic_year.id, class_name, roll)
            base_u = username
            idx = 1
            while User.objects.filter(username=username).exists():
                username = f'{base_u}_{idx}'
                idx += 1

            user = User.objects.create_user(
                username=username,
                password=default_password,
                first_name='',
            )
            yr_prefix = academic_year.name.split('-')[0]
            code = f'STU-{yr_prefix}-{roll:03d}'
            if Student.objects.filter(student_code=code).exists():
                code = f'STU-{academic_year.id}-{class_name}-{roll:03d}'

            student = Student.objects.create(
                user=user,
                student_code=code,
                roll_number=roll,
                full_name='',
                full_name_mr='',
                class_name=class_name,
                division=division,
                school=school,
                academic_year=academic_year,
                preferred_language='mr',
                is_active=True,
            )
            for test in tests:
                StudentTestResult.objects.get_or_create(
                    student=student,
                    practice_test=test,
                    defaults={'max_total': test.total_max_marks, 'is_locked': test.is_locked},
                )
            created += 1

    return created


@teacher_required
@require_POST
def live_marks_bulk_students(request):
    lang = get_current_language(request)
    data = _parse_json_body(request)
    school, active_year = _get_school_and_year(request)
    if not school or not active_year:
        return JsonResponse({'ok': False, 'error': 'School or Academic Year not configured.'}, status=400)

    try:
        start_roll = max(1, int(data.get('start_roll', 1)))
        end_roll = min(200, int(data.get('end_roll', 60)))
    except (ValueError, TypeError):
        return JsonResponse({'ok': False, 'error': translate('err_invalid_number', lang)}, status=400)

    if end_roll < start_roll:
        return JsonResponse({'ok': False, 'error': 'End roll number must be >= start roll number.'}, status=400)

    class_name = (data.get('class_name') or '10').strip()[:20]
    division = (data.get('division') or 'A').strip().upper()[:10] or 'A'
    default_password = (data.get('default_password') or 'student123').strip()
    if len(default_password) < 6:
        default_password = 'student123'

    created = generate_missing_roll_students(
        school=school,
        academic_year=active_year,
        start_roll=start_roll,
        end_roll=end_roll,
        class_name=class_name,
        division=division,
        default_password=default_password,
    )
    total = Student.objects.filter(school=school, academic_year=active_year, is_active=True).count()
    return JsonResponse({
        'ok': True,
        'created': created,
        'total_students': total,
        'message': translate('live_bulk_created_msg', lang, created=created, total=total),
    })


@teacher_required
@require_GET
def live_marks_state(request):
    lang = get_current_language(request)
    test_id = request.GET.get('test', '').strip()
    test = get_object_or_404(PracticeTest, pk=test_id)
    subjects = list(Subject.objects.all().order_by('display_order', 'id'))
    config_map = test.get_subject_config_map()

    subj_param = request.GET.get('subject', '').strip()
    selected_subject = None
    if subj_param and subj_param != 'all' and subj_param.isdigit():
        selected_subject = next((s for s in subjects if s.id == int(subj_param)), None)

    division = request.GET.get('division', '').strip().upper()
    students_qs = Student.objects.filter(
        school=test.school, academic_year=test.academic_year, is_active=True
    ).order_by('roll_number')
    if division:
        students_qs = students_qs.filter(division=division)
    students = list(students_qs)

    since_param = request.GET.get('since', '').strip()
    since_dt = parse_datetime(since_param) if since_param else None

    payload = _build_live_payload(
        test, students, subjects, config_map, lang=lang, selected_subject=selected_subject
    )
    payload['ok'] = True
    payload['since_filter'] = since_dt.isoformat() if since_dt else ''
    return JsonResponse(payload)


@teacher_required
@require_GET
def live_marks_export_csv(request):
    lang = get_current_language(request)
    test_id = request.GET.get('test', '').strip()
    test = get_object_or_404(PracticeTest, pk=test_id)
    subjects = list(Subject.objects.all().order_by('display_order', 'id'))
    config_map = test.get_subject_config_map()

    subj_param = request.GET.get('subject', '').strip()
    selected_subject = None
    if subj_param and subj_param != 'all' and subj_param.isdigit():
        selected_subject = next((s for s in subjects if s.id == int(subj_param)), None)

    division = request.GET.get('division', '').strip().upper()
    students_qs = Student.objects.filter(
        school=test.school, academic_year=test.academic_year, is_active=True
    ).order_by('roll_number')
    if division:
        students_qs = students_qs.filter(division=division)
    students = list(students_qs)

    results_map = {
        r.student_id: r
        for r in StudentTestResult.objects.filter(practice_test=test, student__in=students)
        .prefetch_related('subject_marks', 'subject_marks__entered_by')
    }

    buf = io.StringIO()
    writer = csv.writer(buf)
    target_subjects = [selected_subject] if selected_subject else subjects

    headers = [translate('roll_number', lang), translate('student_name', lang)]
    for s in target_subjects:
        headers.append(f'{s.get_short_name(lang)} (/{_fmt_num(config_map[s.id].max_marks)})')
    if selected_subject:
        headers.extend([translate('status', lang), translate('live_entered_by', lang)])
    else:
        headers.extend([translate('total', lang), translate('percentage', lang), translate('status', lang)])
    writer.writerow(headers)

    for st in students:
        res = results_map.get(st.id)
        marks_map = {m.subject_id: m for m in res.subject_marks.all()} if res else {}
        row = [st.roll_number, st.get_name(lang)]
        for s in target_subjects:
            m = marks_map.get(s.id)
            if not m or m.status == SubjectMarks.STATUS_PENDING:
                row.append('')
            elif m.status == SubjectMarks.STATUS_ABSENT:
                row.append('AB')
            else:
                row.append(_fmt_num(m.marks_obtained))
        if selected_subject:
            m = marks_map.get(selected_subject.id)
            st_lbl = m.status if m else 'pending'
            actor = ''
            if m:
                actor = m.entered_by_name or (m.entered_by.get_full_name() or m.entered_by.username if m.entered_by else '')
            row.extend([st_lbl, actor])
        else:
            if res:
                row.extend([
                    _fmt_num(res.total_obtained) if res.total_obtained is not None else '',
                    f'{res.percentage}%' if res.percentage is not None else '',
                    res.result_status,
                ])
            else:
                row.extend(['', '', 'pending'])
        writer.writerow(row)

    csv_bytes = ('\ufeff' + buf.getvalue()).encode('utf-8')
    suffix = f'_{selected_subject.code}' if selected_subject else '_all'
    resp = HttpResponse(csv_bytes, content_type='text/csv; charset=utf-8')
    resp['Content-Disposition'] = f'attachment; filename="live_marks_test_{test.test_number}{suffix}.csv"'
    return resp
