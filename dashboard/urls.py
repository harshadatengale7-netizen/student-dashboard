from django.urls import path
from .views import auth_views, live_views, student_views, teacher_views

urlpatterns = [
    # Landing & Language Switch
    path('', auth_views.landing_view, name='landing'),
    path('set-language/', auth_views.set_language_view, name='set_language'),
    path('redirect/', auth_views.post_login_redirect, name='post_login_redirect'),

    # Authentication
    path('login/student/', auth_views.student_login_view, name='student_login'),
    path('login/teacher/', auth_views.teacher_login_view, name='teacher_login'),
    path('register/teacher/', auth_views.teacher_register_view, name='teacher_register'),
    path('logout/', auth_views.logout_view, name='logout'),
    path('change-password/', auth_views.change_password_view, name='change_password'),

    # Student Portal
    path('student/dashboard/', student_views.student_dashboard_view, name='student_dashboard'),
    path('student/test/<int:test_id>/', student_views.student_test_detail_view, name='student_test_detail'),
    path('student/report/', student_views.student_report_preview_view, name='student_report_preview'),
    path('student/report/pdf/', student_views.student_report_pdf_view, name='student_report_pdf'),

    # Teacher Portal
    path('teacher/dashboard/', teacher_views.teacher_dashboard_view, name='teacher_dashboard'),
    path('teacher/overview/', teacher_views.school_overview_view, name='school_overview'),

    # Student Management
    path('teacher/students/', teacher_views.students_list_view, name='students_list'),
    path('teacher/students/add/', teacher_views.student_create_view, name='student_create'),
    path('teacher/students/<int:student_id>/', teacher_views.teacher_student_detail_view, name='teacher_student_detail'),
    path('teacher/students/<int:student_id>/edit/', teacher_views.student_edit_view, name='student_edit'),
    path('teacher/students/<int:student_id>/delete/', teacher_views.student_delete_view, name='student_delete'),
    path('teacher/students/<int:student_id>/remark/', teacher_views.save_remark_view, name='save_remark'),
    path('teacher/students/<int:student_id>/report/', teacher_views.teacher_student_report_preview_view, name='teacher_student_report_preview'),
    path('teacher/students/<int:student_id>/report/pdf/', teacher_views.teacher_student_report_pdf_view, name='teacher_student_report_pdf'),

    # Practice Tests Management
    path('teacher/tests/', teacher_views.tests_list_view, name='tests_list'),
    path('teacher/tests/add/', teacher_views.test_create_view, name='test_create'),
    path('teacher/tests/<int:test_id>/edit/', teacher_views.test_edit_view, name='test_edit'),
    path('teacher/tests/<int:test_id>/lock/', teacher_views.test_lock_view, name='test_lock'),
    path('teacher/tests/<int:test_id>/reopen/', teacher_views.test_reopen_view, name='test_reopen'),

    # Marks Entry, Real-Time Live Entry & Import
    path('teacher/live-marks/', live_views.live_marks_view, name='live_marks'),
    path('teacher/live-marks/export/csv/', live_views.live_marks_export_csv, name='live_marks_export_csv'),
    path('teacher/live-marks/api/state/', live_views.live_marks_state, name='live_marks_state'),
    path('teacher/live-marks/api/save-mark/', live_views.live_marks_save_mark, name='live_marks_save_mark'),
    path('teacher/live-marks/api/save-student-name/', live_views.live_marks_save_student_name, name='live_marks_save_student_name'),
    path('teacher/live-marks/api/teacher-name/', live_views.live_marks_save_teacher_name, name='live_marks_save_teacher_name'),
    path('teacher/live-marks/api/bulk-students/', live_views.live_marks_bulk_students, name='live_marks_bulk_students'),
    path('teacher/marks/', teacher_views.marks_entry_redirect_view, name='marks_entry_default'),
    path('teacher/marks/<int:test_id>/', teacher_views.marks_entry_view, name='marks_entry'),
    path('teacher/marks/<int:test_id>/import/', teacher_views.marks_import_view, name='marks_import'),
    path('teacher/marks/<int:test_id>/template/<str:fmt>/', teacher_views.marks_template_download_view, name='marks_template_download'),

    # Exports & Reports
    path('teacher/export/excel/', teacher_views.export_class_excel_view, name='export_class_excel'),
    path('teacher/export/csv/', teacher_views.export_class_csv_view, name='export_class_csv'),
    path('teacher/report/', teacher_views.class_report_preview_view, name='class_report_preview'),
    path('teacher/export/pdf/', teacher_views.class_report_pdf_view, name='export_class_pdf'),

    # Audit & Settings
    path('teacher/audit-log/', teacher_views.audit_log_view, name='audit_log'),
    path('teacher/settings/', teacher_views.school_settings_view, name='school_settings'),
]
