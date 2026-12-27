import io
from decimal import Decimal

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, TestCase
from django.urls import reverse

from dashboard.models import (
    AcademicYear,
    MarksAuditLog,
    PracticeTest,
    School,
    Student,
    StudentTestResult,
    Subject,
    SubjectMarks,
    Teacher,
)
from dashboard.spreadsheet import generate_xlsx_bytes, import_marks_for_test, read_tabular_file


class SSCDashboardTests(TestCase):
    def setUp(self):
        self.school = School.objects.create(
            code='TEST-SCH-1',
            name_en='Test SSC School',
            name_mr='चाचणी माध्यमिक शाळा',
            target_percentage=Decimal('60.00'),
            support_threshold=Decimal('45.00'),
        )
        self.year = AcademicYear.objects.create(name='2025-26', is_active=True)

        self.subjects = []
        defs = [
            ('marathi', 'Marathi', 'मराठी', 80, 28, 1),
            ('hindi', 'Hindi', 'हिंदी', 80, 28, 2),
            ('english', 'English', 'इंग्रजी', 80, 28, 3),
            ('math1', 'Mathematics 1', 'गणित १', 40, 14, 4),
            ('math2', 'Mathematics 2', 'गणित २', 40, 14, 5),
            ('sci1', 'Science 1', 'विज्ञान १', 40, 14, 6),
            ('sci2', 'Science 2', 'विज्ञान २', 40, 14, 7),
            ('history', 'History', 'इतिहास', 40, 14, 8),
            ('geography', 'Geography', 'भूगोल', 40, 14, 9),
        ]
        for code, en, mr, mx, ps, order in defs:
            self.subjects.append(Subject.objects.create(
                code=code, name_en=en, name_mr=mr,
                short_name_en=en[:6], short_name_mr=mr,
                default_max_marks=Decimal(str(mx)),
                default_passing_marks=Decimal(str(ps)),
                display_order=order,
            ))

        self.t_user = User.objects.create_user(username='t1', password='t1password')
        self.teacher = Teacher.objects.create(
            user=self.t_user, school=self.school,
            full_name_en='Teacher One', full_name_mr='शिक्षक एक',
        )

        self.s1_user = User.objects.create_user(
            username=Student.build_username(self.year.id, '10', 1), password='s1password'
        )
        self.student1 = Student.objects.create(
            user=self.s1_user, student_code='STU-1', roll_number=1,
            full_name='Aarav Test', full_name_mr='आरव चाचणी',
            class_name='10', division='A', school=self.school, academic_year=self.year,
        )

        self.s2_user = User.objects.create_user(
            username=Student.build_username(self.year.id, '10', 2), password='s2password'
        )
        self.student2 = Student.objects.create(
            user=self.s2_user, student_code='STU-2', roll_number=2,
            full_name='Sneha Test', full_name_mr='स्नेहा चाचणी',
            class_name='10', division='B', school=self.school, academic_year=self.year,
        )

        self.test1 = PracticeTest.objects.create(
            school=self.school, academic_year=self.year,
            test_number=1, title_en='Practice Test 1', title_mr='सराव चाचणी 1',
        )
        self.test1.ensure_subject_configs()
        self.test2 = PracticeTest.objects.create(
            school=self.school, academic_year=self.year,
            test_number=2, title_en='Practice Test 2', title_mr='सराव चाचणी 2',
        )
        self.test2.ensure_subject_configs()
        self.client = Client()

    def test_duplicate_roll_number_prevented(self):
        dup_user = User.objects.create_user(username='dup_u', password='password123')
        dup = Student(
            user=dup_user, student_code='STU-DUP', roll_number=1,
            full_name='Duplicate Student', class_name='10', division='B',
            school=self.school, academic_year=self.year,
        )
        with self.assertRaises(ValidationError):
            dup.clean()

    def test_default_language_is_marathi_and_switcher_works(self):
        res = self.client.get(reverse('landing'))
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, 'मराठी')
        self.assertContains(res, 'विद्यार्थी विभाग')

        # Switch to English
        self.client.post(reverse('set_language'), {'lang': 'en', 'next': '/'})
        res_en = self.client.get(reverse('landing'))
        self.assertContains(res_en, 'Student Portal')

    def test_student_rbac_and_login(self):
        # Login as student 1
        res = self.client.post(reverse('student_login'), {
            'roll_number': 1, 'class_name': '10',
            'academic_year': self.year.id, 'password': 's1password',
        })
        self.assertRedirects(res, reverse('student_dashboard'))

        # Student CAN access own dashboard
        dash = self.client.get(reverse('student_dashboard'))
        self.assertEqual(dash.status_code, 200)

        # Student CANNOT access teacher dashboard or other student's detail view
        t_dash = self.client.get(reverse('teacher_dashboard'))
        self.assertRedirects(t_dash, reverse('student_dashboard'))
        other = self.client.get(reverse('teacher_student_detail', args=[self.student2.id]))
        self.assertRedirects(other, reverse('student_dashboard'))

    def test_missing_marks_never_treated_as_zero(self):
        res = StudentTestResult.objects.create(student=self.student1, practice_test=self.test1)
        # Enter only 2 of 9 subjects
        SubjectMarks.objects.create(
            result=res, subject=self.subjects[0],
            marks_obtained=Decimal('60'), max_marks=Decimal('80'), status='evaluated',
        )
        SubjectMarks.objects.create(
            result=res, subject=self.subjects[1],
            marks_obtained=Decimal('65'), max_marks=Decimal('80'), status='evaluated',
        )
        res.recalculate(save=True)
        self.assertEqual(res.result_status, StudentTestResult.STATUS_PARTIAL)
        self.assertIsNone(res.percentage)
        self.assertEqual(res.total_obtained, Decimal('125'))
        self.assertEqual(res.pending_count, 7)

    def test_absent_validation_and_bounds(self):
        res = StudentTestResult.objects.create(student=self.student1, practice_test=self.test1)
        # Negative mark rejected
        m_neg = SubjectMarks(
            result=res, subject=self.subjects[0],
            marks_obtained=Decimal('-5'), max_marks=Decimal('80'), status='evaluated',
        )
        with self.assertRaises(ValidationError):
            m_neg.clean()
        # Exceeding max rejected
        m_hi = SubjectMarks(
            result=res, subject=self.subjects[0],
            marks_obtained=Decimal('85'), max_marks=Decimal('80'), status='evaluated',
        )
        with self.assertRaises(ValidationError):
            m_hi.clean()

    def test_manual_marks_entry_lock_reopen_and_audit(self):
        self.client.force_login(self.t_user)
        post_data = {}
        for s in self.subjects:
            post_data[f'm_{self.student1.id}_{s.id}'] = '30'
        resp = self.client.post(reverse('marks_entry', args=[self.test1.id]), post_data)
        self.assertEqual(resp.status_code, 302)

        res = StudentTestResult.objects.get(student=self.student1, practice_test=self.test1)
        self.assertEqual(res.result_status, 'evaluated')
        self.assertEqual(res.total_obtained, Decimal('270'))
        self.assertTrue(MarksAuditLog.objects.filter(practice_test=self.test1, action='create').exists())

        # Lock test -> editing must be blocked
        self.client.post(reverse('test_lock', args=[self.test1.id]))
        self.test1.refresh_from_db()
        self.assertTrue(self.test1.is_locked)
        post_data[f'm_{self.student1.id}_{self.subjects[0].id}'] = '70'
        self.client.post(reverse('marks_entry', args=[self.test1.id]), post_data)
        m = SubjectMarks.objects.get(result=res, subject=self.subjects[0])
        self.assertEqual(m.marks_obtained, Decimal('30'))

        # Reopen -> editing works and logs audit
        self.client.post(reverse('test_reopen', args=[self.test1.id]))
        self.client.post(reverse('marks_entry', args=[self.test1.id]), post_data)
        m.refresh_from_db()
        self.assertEqual(m.marks_obtained, Decimal('70'))
        self.assertTrue(MarksAuditLog.objects.filter(practice_test=self.test1, action='update').exists())

    def test_csv_and_xlsx_import_export(self):
        # Test CSV import with blank (pending) and AB (absent)
        csv_content = (
            'Roll Number,marathi,hindi,english,math1,math2,sci1,sci2,history,geography\n'
            '1,70,68,65,35,34,36,33,AB,\n'
            '2,999,60,60,30,30,30,30,30,30\n'
        ).encode('utf-8')
        f = SimpleUploadedFile('marks.csv', csv_content, content_type='text/csv')
        summary = import_marks_for_test(self.test2, f, self.t_user)
        self.assertGreater(summary['updated'], 0)
        self.assertEqual(len(summary['errors']), 1)  # 999 > 80 rejected

        r1 = StudentTestResult.objects.get(student=self.student1, practice_test=self.test2)
        self.assertEqual(r1.result_status, 'partial')  # geography blank -> pending, never 0!
        hist_m = SubjectMarks.objects.get(result=r1, subject__code='history')
        self.assertEqual(hist_m.status, 'absent')
        self.assertIsNone(hist_m.marks_obtained)

        # Test pure-Python XLSX round-trip
        xlsx_bytes = generate_xlsx_bytes('Test', ['Roll Number', 'marathi'], [[1, 72], [2, 'AB']])
        up_xlsx = SimpleUploadedFile('test.xlsx', xlsx_bytes)
        headers, rows = read_tabular_file(up_xlsx)
        self.assertEqual(headers, ['Roll Number', 'marathi'])
        self.assertEqual(rows[0], ['1', '72'])
        self.assertEqual(rows[1], ['2', 'AB'])

    def test_teacher_exports_endpoints(self):
        self.client.force_login(self.t_user)
        self.assertEqual(self.client.get(reverse('teacher_dashboard')).status_code, 200)
        self.assertEqual(self.client.get(reverse('school_overview')).status_code, 200)
        self.assertEqual(self.client.get(reverse('export_class_excel')).status_code, 200)
        self.assertEqual(self.client.get(reverse('export_class_csv')).status_code, 200)
        self.assertEqual(self.client.get(reverse('class_report_preview')).status_code, 200)
        self.assertEqual(self.client.get(reverse('marks_template_download', args=[self.test1.id, 'xlsx'])).status_code, 200)
        self.assertEqual(self.client.get(reverse('marks_template_download', args=[self.test1.id, 'csv'])).status_code, 200)
        self.assertEqual(self.client.get(reverse('audit_log')).status_code, 200)
        self.assertEqual(self.client.get(reverse('school_settings')).status_code, 200)

    def test_live_marks_entry_teacher_name_and_sync(self):
        import json

        # Student must NOT access live marks APIs or page
        self.client.force_login(self.s1_user)
        self.assertRedirects(self.client.get(reverse('live_marks')), reverse('student_dashboard'))
        self.assertRedirects(self.client.get(reverse('live_marks_state') + f'?test={self.test1.id}'), reverse('student_dashboard'))

        # Teacher logs in and uses live marks page
        self.client.force_login(self.t_user)
        page = self.client.get(reverse('live_marks') + f'?test={self.test1.id}&subject={self.subjects[0].id}')
        self.assertEqual(page.status_code, 200)
        self.assertContains(page, 'liveTeacherNameInput')

        # Save teacher name
        t_resp = self.client.post(
            reverse('live_marks_save_teacher_name'),
            data=json.dumps({'teacher_name': 'Mrs. Kulkarni', 'update_profile': True}),
            content_type='application/json',
        )
        self.assertEqual(t_resp.status_code, 200)
        self.assertTrue(t_resp.json()['ok'])

        # Auto-save a valid mark with teacher name recorded
        m_resp = self.client.post(
            reverse('live_marks_save_mark'),
            data=json.dumps({
                'test_id': self.test1.id,
                'student_id': self.student1.id,
                'subject_id': self.subjects[0].id,
                'value': '72',
                'teacher_name': 'Mrs. Kulkarni',
                'stats_subject_id': str(self.subjects[0].id),
            }),
            content_type='application/json',
        )
        self.assertEqual(m_resp.status_code, 200)
        payload = m_resp.json()
        self.assertTrue(payload['ok'])
        self.assertEqual(payload['mark']['value'], '72')
        self.assertEqual(payload['mark']['updated_by'], 'Mrs. Kulkarni')
        self.assertEqual(payload['stats']['evaluated_count'], 1)
        self.assertEqual(payload['stats']['avg_marks'], 72.0)

        # Reject marks exceeding max
        bad_resp = self.client.post(
            reverse('live_marks_save_mark'),
            data=json.dumps({
                'test_id': self.test1.id,
                'student_id': self.student1.id,
                'subject_id': self.subjects[0].id,
                'value': '95',
            }),
            content_type='application/json',
        )
        self.assertEqual(bad_resp.status_code, 400)
        self.assertFalse(bad_resp.json()['ok'])

        # Mark student 2 Absent
        ab_resp = self.client.post(
            reverse('live_marks_save_mark'),
            data=json.dumps({
                'test_id': self.test1.id,
                'student_id': self.student2.id,
                'subject_id': self.subjects[0].id,
                'value': 'AB',
                'teacher_name': 'Mrs. Kulkarni',
                'stats_subject_id': str(self.subjects[0].id),
            }),
            content_type='application/json',
        )
        self.assertEqual(ab_resp.status_code, 200)
        self.assertEqual(ab_resp.json()['mark']['status'], 'absent')
        self.assertEqual(ab_resp.json()['stats']['absent_count'], 1)

        # Audit log records teacher name
        self.assertTrue(
            MarksAuditLog.objects.filter(
                practice_test=self.test1,
                student=self.student1,
                changed_by_name='Mrs. Kulkarni',
            ).exists()
        )

        # Inline student name edit
        n_resp = self.client.post(
            reverse('live_marks_save_student_name'),
            data=json.dumps({'student_id': self.student1.id, 'name': 'Aarav Sharma'}),
            content_type='application/json',
        )
        self.assertEqual(n_resp.status_code, 200)
        self.student1.refresh_from_db()
        self.assertIn('Aarav Sharma', (self.student1.full_name, self.student1.full_name_mr))

        # Polling state endpoint & CSV export
        state_resp = self.client.get(reverse('live_marks_state') + f'?test={self.test1.id}&subject={self.subjects[0].id}')
        self.assertEqual(state_resp.status_code, 200)
        self.assertEqual(len(state_resp.json()['rows']), 2)
        csv_resp = self.client.get(reverse('live_marks_export_csv') + f'?test={self.test1.id}&subject={self.subjects[0].id}')
        self.assertEqual(csv_resp.status_code, 200)
        self.assertIn(b'Mrs. Kulkarni', csv_resp.content)

        # Bulk generate roll numbers 1..10 (keeps existing 1..2 intact, adds 8)
        b_resp = self.client.post(
            reverse('live_marks_bulk_students'),
            data=json.dumps({'start_roll': 1, 'end_roll': 10, 'class_name': '10', 'division': 'A'}),
            content_type='application/json',
        )
        self.assertEqual(b_resp.status_code, 200)
        self.assertEqual(b_resp.json()['created'], 8)
        self.assertEqual(b_resp.json()['total_students'], 10)

        # Locked test rejects live mark edit
        self.test1.lock(self.t_user)
        lock_resp = self.client.post(
            reverse('live_marks_save_mark'),
            data=json.dumps({
                'test_id': self.test1.id,
                'student_id': self.student1.id,
                'subject_id': self.subjects[0].id,
                'value': '60',
            }),
            content_type='application/json',
        )
        self.assertEqual(lock_resp.status_code, 403)

    def test_teacher_login_honors_next_param(self):
        res = self.client.post(reverse('teacher_login'), {
            'username': 't1',
            'password': 't1password',
            'next': reverse('live_marks'),
        })
        self.assertRedirects(res, reverse('live_marks'))

    def test_teacher_self_registration(self):
        # Register a brand-new teacher with their own chosen username & password
        res = self.client.post(reverse('teacher_register'), {
            'full_name': 'Meena Kulkarni',
            'full_name_mr': 'मीना कुलकर्णी',
            'username': 'meena_mam',
            'password': 'mypassword99',
            'confirm_password': 'mypassword99',
        })
        self.assertRedirects(res, reverse('live_marks'))
        self.assertTrue(Teacher.objects.filter(user__username='meena_mam', full_name_en='Meena Kulkarni').exists())

        # Verify logout + login with case-insensitive custom username & password works
        self.client.post(reverse('logout'))
        login_res = self.client.post(reverse('teacher_login'), {
            'username': 'Meena_Mam',
            'password': 'mypassword99',
            'next': reverse('live_marks'),
        })
        self.assertRedirects(login_res, reverse('live_marks'))
