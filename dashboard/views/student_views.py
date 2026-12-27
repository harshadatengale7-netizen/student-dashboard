import json
from django.contrib import messages
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.template.loader import render_to_string
from django.utils import timezone

from dashboard.analytics import build_student_analytics
from dashboard.decorators import student_required
from dashboard.models import PracticeTest, StudentTestResult, Subject, SubjectMarks
from dashboard.pdf_export import (
    build_bar_chart_svg,
    build_line_chart_svg,
    render_html_to_pdf_bytes,
)
from dashboard.translations import get_current_language, translate


def build_student_report_context(student, lang='mr'):
    analytics = build_student_analytics(student, lang=lang)
    cd = analytics['chart_data']
    line_svg = build_line_chart_svg(
        cd['testLabels'], cd['testPercentages'], target_pct=analytics['target_pct']
    )
    bar_svg = build_bar_chart_svg(
        cd['subjectLabels'], cd['subjectAverages'], target_pct=analytics['target_pct']
    )
    return {
        **analytics,
        'school': student.school,
        'lang': lang,
        't': translate_dict(lang),
        'line_svg': line_svg,
        'bar_svg': bar_svg,
        'generated_at': timezone.localtime(timezone.now()),
        'is_pdf': False,
    }


def translate_dict(lang):
    from dashboard.translations import get_all_for_lang
    return get_all_for_lang(lang)


@student_required
def student_dashboard_view(request):
    lang = get_current_language(request)
    student = request.user.student_profile
    analytics = build_student_analytics(student, lang=lang)
    return render(request, 'student/dashboard.html', {
        **analytics,
        'chart_data_json': json.dumps(analytics['chart_data'], ensure_ascii=False),
        'is_teacher_view': False,
    })


@student_required
def student_test_detail_view(request, test_id):
    lang = get_current_language(request)
    student = request.user.student_profile
    test = get_object_or_404(
        PracticeTest,
        pk=test_id,
        school=student.school,
        academic_year=student.academic_year,
    )
    result = StudentTestResult.objects.filter(student=student, practice_test=test).first()
    config_map = test.get_subject_config_map()
    subjects = list(Subject.objects.all().order_by('display_order', 'id'))
    marks_by_subj = {}
    if result:
        marks_by_subj = {m.subject_id: m for m in result.subject_marks.select_related('subject')}

    rows = []
    for subj in subjects:
        cfg = config_map[subj.id]
        m = marks_by_subj.get(subj.id)
        if not m or m.status == SubjectMarks.STATUS_PENDING:
            status = 'pending'
            marks = None
            pct = None
            passed = None
        elif m.status == SubjectMarks.STATUS_ABSENT:
            status = 'absent'
            marks = None
            pct = None
            passed = False
        else:
            status = 'evaluated'
            marks = m.marks_obtained
            pct = m.percentage
            passed = marks >= cfg.passing_marks if marks is not None else None
        rows.append({
            'subject': subj,
            'max_marks': cfg.max_marks,
            'passing_marks': cfg.passing_marks,
            'status': status,
            'marks': marks,
            'pct': pct,
            'passed': passed,
        })

    return render(request, 'student/test_detail.html', {
        'student': student,
        'test': test,
        'result': result,
        'rows': rows,
    })


@student_required
def student_report_preview_view(request):
    lang = get_current_language(request)
    student = request.user.student_profile
    ctx = build_student_report_context(student, lang=lang)
    return render(request, 'reports/student_report.html', ctx)


@student_required
def student_report_pdf_view(request):
    lang = get_current_language(request)
    student = request.user.student_profile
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
    return redirect('student_report_preview')
