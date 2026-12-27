"""
Performance analytics engine for students, classes, and school-level overviews.
Computes trends, subject insights, supportive educational messages, and Chart.js datasets.
Never treats missing/pending marks as zero.
"""
from collections import Counter, defaultdict
from decimal import Decimal, ROUND_HALF_UP
from .models import (
    PracticeTest,
    School,
    Student,
    StudentTestResult,
    Subject,
    SubjectMarks,
    TeacherRemarks,
)
from .translations import translate


def _to_float(val):
    if val is None:
        return None
    try:
        return round(float(val), 2)
    except (TypeError, ValueError):
        return None


def _compute_trend(percentages):
    """
    Determine trend from chronological list of evaluated test percentages.
    Returns tuple: (trend_code, last_delta)
    """
    if len(percentages) < 2:
        return 'insufficient', None

    last_delta = round(percentages[-1] - percentages[-2], 2)
    overall_delta = percentages[-1] - percentages[0]

    # Compare average of first half vs second half for stability
    mid = len(percentages) // 2
    first_half_avg = sum(percentages[:mid]) / len(percentages[:mid])
    second_half_avg = sum(percentages[mid:]) / len(percentages[mid:])
    half_diff = second_half_avg - first_half_avg

    if half_diff >= 2.0 or overall_delta >= 4.0:
        return 'improving', last_delta
    if half_diff <= -2.5 or overall_delta <= -4.0:
        return 'needs_attention', last_delta
    return 'steady', last_delta


def build_student_analytics(student, lang='mr'):
    """Build complete analytics context for a single student."""
    school = student.school
    target_pct = float(school.target_percentage) if school else 60.0
    support_pct = float(school.support_threshold) if school else 45.0

    tests = list(
        PracticeTest.objects.filter(
            school=student.school,
            academic_year=student.academic_year,
            is_active=True,
        ).prefetch_related('subject_configs__subject').order_by('test_number')
    )
    subjects = list(Subject.objects.all().order_by('display_order', 'id'))

    results_qs = StudentTestResult.objects.filter(
        student=student,
        practice_test__in=tests,
    ).select_related('practice_test').prefetch_related('subject_marks__subject')

    results_by_test = {r.practice_test_id: r for r in results_qs}

    # Build subject-wise matrix across all tests
    subject_rows = []
    subject_pct_series = {}       # subject_id -> list of (test_num, pct)
    subject_avg_map = {}          # subject_id -> avg pct
    subject_improvement = []      # list of dicts with delta

    for subj in subjects:
        cells = []
        pct_points = []
        obtained_list = []
        max_list = []

        for test in tests:
            res = results_by_test.get(test.id)
            mark_obj = None
            if res:
                for m in res.subject_marks.all():
                    if m.subject_id == subj.id:
                        mark_obj = m
                        break

            if mark_obj is None or mark_obj.status == SubjectMarks.STATUS_PENDING:
                cells.append({
                    'test_id': test.id,
                    'test_number': test.test_number,
                    'status': 'pending',
                    'marks': None,
                    'max_marks': None,
                    'pct': None,
                })
            elif mark_obj.status == SubjectMarks.STATUS_ABSENT:
                cells.append({
                    'test_id': test.id,
                    'test_number': test.test_number,
                    'status': 'absent',
                    'marks': None,
                    'max_marks': _to_float(mark_obj.max_marks),
                    'pct': None,
                })
            else:
                m_pct = _to_float(mark_obj.percentage)
                cells.append({
                    'test_id': test.id,
                    'test_number': test.test_number,
                    'status': 'evaluated',
                    'marks': _to_float(mark_obj.marks_obtained),
                    'max_marks': _to_float(mark_obj.max_marks),
                    'pct': m_pct,
                })
                if m_pct is not None:
                    pct_points.append((test.test_number, m_pct))
                if mark_obj.marks_obtained is not None and mark_obj.max_marks:
                    obtained_list.append(float(mark_obj.marks_obtained))
                    max_list.append(float(mark_obj.max_marks))

        avg_pct = round(sum(p for _, p in pct_points) / len(pct_points), 1) if pct_points else None
        subject_pct_series[subj.id] = pct_points
        subject_avg_map[subj.id] = avg_pct

        delta = None
        if len(pct_points) >= 2:
            delta = round(pct_points[-1][1] - pct_points[0][1], 1)

        row = {
            'subject': subj,
            'name': subj.get_name(lang),
            'short_name': subj.get_short_name(lang),
            'cells': cells,
            'avg_pct': avg_pct,
            'delta': delta,
            'first_pct': pct_points[0][1] if pct_points else None,
            'latest_pct': pct_points[-1][1] if pct_points else None,
            'needs_practice': avg_pct is not None and avg_pct < target_pct,
            'is_support': avg_pct is not None and avg_pct < support_pct,
        }
        subject_rows.append(row)
        if delta is not None:
            subject_improvement.append(row)

    # Test-wise summary rows
    test_summaries = []
    evaluated_percentages = []
    test_labels = []
    test_chart_pcts = []
    test_subject_matrix = {}  # test_id -> {label, pcts: [...]}

    for test in tests:
        res = results_by_test.get(test.id)
        t_label = test.get_title(lang)
        test_labels.append(t_label)
        if res and res.result_status == StudentTestResult.STATUS_EVALUATED and res.percentage is not None:
            pct_val = _to_float(res.percentage)
            evaluated_percentages.append(pct_val)
            test_chart_pcts.append(pct_val)
        else:
            test_chart_pcts.append(None)

        # Subject percentages for this specific test (for Chart 5 comparison)
        per_subj_pcts = []
        for s_row in subject_rows:
            match_cell = next((c for c in s_row['cells'] if c['test_id'] == test.id), None)
            per_subj_pcts.append(match_cell['pct'] if match_cell else None)
        test_subject_matrix[str(test.id)] = {
            'title': t_label,
            'test_number': test.test_number,
            'pcts': per_subj_pcts,
        }

        test_summaries.append({
            'test': test,
            'title': t_label,
            'result': res,
            'status': res.result_status if res else 'pending',
            'total_obtained': _to_float(res.total_obtained) if res else None,
            'max_total': _to_float(res.max_total) if res else _to_float(test.total_max_marks),
            'percentage': _to_float(res.percentage) if res else None,
            'grade': res.grade if res else '',
        })

    # Summary KPIs
    tests_completed = len(evaluated_percentages)
    latest_pct = evaluated_percentages[-1] if evaluated_percentages else None
    highest_pct = max(evaluated_percentages) if evaluated_percentages else None
    overall_avg = round(sum(evaluated_percentages) / tests_completed, 2) if tests_completed else None

    trend_code, last_delta = _compute_trend(evaluated_percentages)

    # Academic insights
    scored_subjects = [r for r in subject_rows if r['avg_pct'] is not None]
    highest_subject = max(scored_subjects, key=lambda r: r['avg_pct']) if scored_subjects else None
    lowest_subject = min(scored_subjects, key=lambda r: r['avg_pct']) if scored_subjects else None
    most_improved = max(subject_improvement, key=lambda r: r['delta']) if subject_improvement else None
    focus_subjects = sorted(
        [r for r in scored_subjects if r['avg_pct'] < target_pct],
        key=lambda r: r['avg_pct'],
    )

    trend_message = translate(f'insight_trend_{trend_code}', lang)
    last_change_message = None
    if last_delta is not None:
        if last_delta > 0:
            last_change_message = translate('insight_latest_up', lang, delta=f'{abs(last_delta):.1f}')
        elif last_delta < 0:
            last_change_message = translate('insight_latest_down', lang, delta=f'{abs(last_delta):.1f}')
        else:
            last_change_message = translate('insight_latest_same', lang)

    encouraging_tips = []
    if highest_subject:
        encouraging_tips.append({
            'type': 'strong',
            'text': translate(
                'insight_strong_subject', lang,
                subject=highest_subject['name'],
                pct=f"{highest_subject['avg_pct']:.1f}",
            ),
        })
    if focus_subjects:
        for fs in focus_subjects[:3]:
            encouraging_tips.append({
                'type': 'focus',
                'text': translate(
                    'insight_encourage_subject', lang,
                    subject=fs['name'],
                    pct=f"{fs['avg_pct']:.1f}",
                ),
            })
    elif scored_subjects:
        encouraging_tips.append({
            'type': 'strong',
            'text': translate('insight_no_weak', lang),
        })

    # Teacher remarks
    overall_remark = TeacherRemarks.objects.filter(
        student=student, practice_test__isnull=True
    ).select_related('teacher').first()
    test_remarks = list(
        TeacherRemarks.objects.filter(
            student=student, practice_test__isnull=False
        ).select_related('teacher', 'practice_test').order_by('practice_test__test_number')
    )

    # Sorted subjects for strongest/weakest horizontal chart
    sorted_by_score = sorted(scored_subjects, key=lambda r: r['avg_pct'], reverse=True)

    # Chart.js data bundle
    chart_data = {
        'targetPct': target_pct,
        'supportPct': support_pct,
        'testLabels': test_labels,
        'testPercentages': test_chart_pcts,
        'subjectLabels': [r['short_name'] for r in subject_rows],
        'subjectFullLabels': [r['name'] for r in subject_rows],
        'subjectAverages': [r['avg_pct'] for r in subject_rows],
        'improvementLabels': [r['short_name'] for r in subject_improvement],
        'improvementDeltas': [r['delta'] for r in subject_improvement],
        'strengthLabels': [r['name'] for r in sorted_by_score],
        'strengthValues': [r['avg_pct'] for r in sorted_by_score],
        'testSubjectMatrix': test_subject_matrix,
        'testOptions': [
            {'id': str(ts['test'].id), 'title': ts['title']}
            for ts in test_summaries
            if ts['status'] in ('evaluated', 'partial')
        ],
    }

    return {
        'student': student,
        'tests': tests,
        'subjects': subjects,
        'subject_rows': subject_rows,
        'test_summaries': test_summaries,
        'tests_completed': tests_completed,
        'total_tests': len(tests),
        'latest_pct': latest_pct,
        'highest_pct': highest_pct,
        'overall_avg': overall_avg,
        'trend_code': trend_code,
        'last_delta': last_delta,
        'highest_subject': highest_subject,
        'lowest_subject': lowest_subject,
        'most_improved': most_improved,
        'focus_subjects': focus_subjects,
        'trend_message': trend_message,
        'last_change_message': last_change_message,
        'encouraging_tips': encouraging_tips,
        'overall_remark': overall_remark,
        'test_remarks': test_remarks,
        'target_pct': target_pct,
        'support_pct': support_pct,
        'chart_data': chart_data,
    }


def build_class_analytics(school, academic_year, lang='mr', division=None):
    """Build complete analytics context for Teacher Dashboard and School Overview."""
    target_pct = float(school.target_percentage) if school else 60.0
    support_pct = float(school.support_threshold) if school else 45.0

    students_qs = Student.objects.filter(
        school=school, academic_year=academic_year, is_active=True
    ).select_related('school', 'academic_year').order_by('roll_number', 'full_name')
    if division:
        students_qs = students_qs.filter(division=division)
    students = list(students_qs)

    divisions = list(
        Student.objects.filter(school=school, academic_year=academic_year, is_active=True)
        .values_list('division', flat=True).distinct().order_by('division')
    )

    tests = list(
        PracticeTest.objects.filter(school=school, academic_year=academic_year, is_active=True)
        .order_by('test_number')
    )
    subjects = list(Subject.objects.all().order_by('display_order', 'id'))

    results_qs = StudentTestResult.objects.filter(
        student__in=students, practice_test__in=tests
    ).select_related('student', 'practice_test')
    results_map = {(r.student_id, r.practice_test_id): r for r in results_qs}

    # Per-subject percentages across class
    subj_marks_qs = SubjectMarks.objects.filter(
        result__student__in=students,
        result__practice_test__in=tests,
        status=SubjectMarks.STATUS_EVALUATED,
        marks_obtained__isnull=False,
    ).select_related('subject')
    subj_pct_buckets = defaultdict(list)
    for m in subj_marks_qs:
        if m.max_marks and m.max_marks > 0:
            subj_pct_buckets[m.subject_id].append(float(m.marks_obtained / m.max_marks * 100))

    # Per-test averages and completion counts
    test_avg_map = {}
    test_completion_rows = []
    for test in tests:
        eval_pcts = []
        eval_cnt = 0
        partial_cnt = 0
        absent_cnt = 0
        pending_cnt = 0
        for st in students:
            res = results_map.get((st.id, test.id))
            if not res or res.result_status == 'pending':
                pending_cnt += 1
            elif res.result_status == 'partial':
                partial_cnt += 1
            elif res.result_status == 'absent':
                absent_cnt += 1
            elif res.result_status == 'evaluated':
                eval_cnt += 1
                if res.percentage is not None:
                    eval_pcts.append(float(res.percentage))

        avg = round(sum(eval_pcts) / len(eval_pcts), 1) if eval_pcts else None
        test_avg_map[test.id] = avg
        total_st = len(students)
        completion_pct = round((eval_cnt + absent_cnt) / total_st * 100, 1) if total_st else 0.0
        test_completion_rows.append({
            'test': test,
            'title': test.get_title(lang),
            'avg_pct': avg,
            'evaluated': eval_cnt,
            'partial': partial_cnt,
            'absent': absent_cnt,
            'pending': pending_cnt,
            'total_students': total_st,
            'completion_pct': completion_pct,
        })

    # Per-student summary rows
    student_rows = []
    class_avgs = []
    students_completed = 0
    students_below_target = 0
    students_improving = 0
    students_support = 0
    highest_student_row = None
    grade_counter = Counter()
    division_buckets = defaultdict(list)

    for st in students:
        test_cells = []
        eval_pcts = []
        for test in tests:
            res = results_map.get((st.id, test.id))
            if res and res.result_status == 'evaluated' and res.percentage is not None:
                pv = _to_float(res.percentage)
                eval_pcts.append(pv)
                test_cells.append({
                    'test_id': test.id,
                    'status': 'evaluated',
                    'pct': pv,
                    'grade': res.grade,
                })
            elif res and res.result_status == 'absent':
                test_cells.append({'test_id': test.id, 'status': 'absent', 'pct': None, 'grade': 'AB'})
            elif res and res.result_status == 'partial':
                test_cells.append({'test_id': test.id, 'status': 'partial', 'pct': None, 'grade': ''})
            else:
                test_cells.append({'test_id': test.id, 'status': 'pending', 'pct': None, 'grade': ''})

        overall_avg = round(sum(eval_pcts) / len(eval_pcts), 2) if eval_pcts else None
        trend_code, last_delta = _compute_trend(eval_pcts)

        below_target = overall_avg is not None and overall_avg < target_pct
        needs_support = (overall_avg is not None and overall_avg < support_pct) or (
            trend_code == 'needs_attention' and overall_avg is not None and overall_avg < target_pct
        )

        if overall_avg is not None:
            students_completed += 1
            class_avgs.append(overall_avg)
            division_buckets[st.division].append(overall_avg)
            if overall_avg >= 75:
                grade_counter['A+'] += 1
            elif overall_avg >= 60:
                grade_counter['A'] += 1
            elif overall_avg >= 45:
                grade_counter['B'] += 1
            elif overall_avg >= 35:
                grade_counter['C'] += 1
            else:
                grade_counter['D'] += 1

        if below_target:
            students_below_target += 1
        if trend_code == 'improving':
            students_improving += 1
        if needs_support:
            students_support += 1

        row = {
            'student': st,
            'roll_number': st.roll_number,
            'name': st.get_name(lang),
            'division': st.division,
            'test_cells': test_cells,
            'tests_completed': len(eval_pcts),
            'overall_avg': overall_avg,
            'latest_pct': eval_pcts[-1] if eval_pcts else None,
            'trend_code': trend_code,
            'last_delta': last_delta,
            'below_target': below_target,
            'needs_support': needs_support,
        }
        student_rows.append(row)

        if overall_avg is not None:
            if highest_student_row is None or overall_avg > highest_student_row['overall_avg']:
                highest_student_row = row

    class_average = round(sum(class_avgs) / len(class_avgs), 2) if class_avgs else None

    # Division comparison
    division_stats = []
    for div_name, vals in sorted(division_buckets.items()):
        division_stats.append({
            'division': div_name,
            'student_count': len(vals),
            'avg_pct': round(sum(vals) / len(vals), 2) if vals else None,
            'highest': max(vals) if vals else None,
            'lowest': min(vals) if vals else None,
        })

    # Subject-wise class average
    subject_stats = []
    for subj in subjects:
        vals = subj_pct_buckets.get(subj.id, [])
        avg = round(sum(vals) / len(vals), 1) if vals else None
        subject_stats.append({
            'subject': subj,
            'name': subj.get_name(lang),
            'short_name': subj.get_short_name(lang),
            'avg_pct': avg,
        })

    # Grade distribution ordered A+ -> D
    grade_keys = ['A+', 'A', 'B', 'C', 'D']
    chart_data = {
        'targetPct': target_pct,
        'supportPct': support_pct,
        'testLabels': [t.get_title(lang) for t in tests],
        'testAverages': [test_avg_map.get(t.id) for t in tests],
        'subjectLabels': [s['short_name'] for s in subject_stats],
        'subjectFullLabels': [s['name'] for s in subject_stats],
        'subjectAverages': [s['avg_pct'] for s in subject_stats],
        'gradeLabels': [translate(f'grade_{g}', lang) for g in grade_keys],
        'gradeCounts': [grade_counter.get(g, 0) for g in grade_keys],
    }

    top_performers = sorted(
        [r for r in student_rows if r['overall_avg'] is not None],
        key=lambda r: r['overall_avg'],
        reverse=True,
    )[:5]
    support_list = sorted(
        [r for r in student_rows if r['needs_support']],
        key=lambda r: r['overall_avg'] if r['overall_avg'] is not None else 999,
    )

    tests_conducted = sum(1 for t in test_completion_rows if t['evaluated'] > 0 or t['absent'] > 0)

    return {
        'tests': tests,
        'subjects': subjects,
        'divisions': divisions,
        'selected_division': division or '',
        'total_students': len(students),
        'total_tests_conducted': tests_conducted,
        'total_tests_configured': len(tests),
        'students_completed': students_completed,
        'class_average': class_average,
        'highest_student': highest_student_row,
        'students_below_target': students_below_target,
        'students_improving': students_improving,
        'students_support': students_support,
        'student_rows': student_rows,
        'test_completion_rows': test_completion_rows,
        'division_stats': division_stats,
        'subject_stats': subject_stats,
        'top_performers': top_performers,
        'support_list': support_list,
        'target_pct': target_pct,
        'support_pct': support_pct,
        'chart_data': chart_data,
    }
