import datetime
import random
from decimal import Decimal

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.db import transaction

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
    TeacherRemarks,
    TestSubjectConfig,
)


SUBJECTS_DATA = [
    ('marathi', 'Marathi', 'मराठी', 'Marathi', 'मराठी', 80, 28, 1),
    ('hindi', 'Hindi', 'हिंदी', 'Hindi', 'हिंदी', 80, 28, 2),
    ('english', 'English', 'इंग्रजी', 'English', 'इंग्रजी', 80, 28, 3),
    ('math1', 'Mathematics 1', 'गणित १', 'Math 1', 'गणित १', 40, 14, 4),
    ('math2', 'Mathematics 2', 'गणित २', 'Math 2', 'गणित २', 40, 14, 5),
    ('sci1', 'Science 1', 'विज्ञान १', 'Sci 1', 'विज्ञान १', 40, 14, 6),
    ('sci2', 'Science 2', 'विज्ञान २', 'Sci 2', 'विज्ञान २', 40, 14, 7),
    ('history', 'History', 'इतिहास', 'History', 'इतिहास', 40, 14, 8),
    ('geography', 'Geography', 'भूगोल', 'Geo', 'भूगोल', 40, 14, 9),
]

# (roll, en_name, mr_name, division, base_pct, trend_per_test, contact)
STUDENTS_DATA = [
    (1, '', '', 'A', 76, 2.3, ''),
    (2, '', '', 'A', 82, 1.5, ''),
    (3, '', '', 'A', 54, 3.2, ''),
    (4, '', '', 'A', 68, 1.2, ''),
    (5, '', '', 'A', 42, 2.0, ''),
    (6, '', '', 'A', 73, 0.8, ''),
    (7, '', '', 'A', 58, -1.8, ''),
    (8, '', '', 'A', 86, 1.1, ''),
    (9, '', '', 'A', 38, 1.6, ''),
    (10, '', '', 'A', 64, 2.5, ''),
    (11, '', '', 'A', 49, -1.2, ''),
    (12, '', '', 'A', 79, 1.7, ''),
    (13, '', '', 'A', 61, 0.3, ''),
    (14, '', '', 'A', 44, -2.0, ''),
    (15, '', '', 'A', 66, 2.8, ''),
]

TEST_DATES = [
    (1, datetime.date(2025, 10, 12), True),
    (2, datetime.date(2025, 11, 9), True),
    (3, datetime.date(2025, 12, 7), True),
    (4, datetime.date(2026, 1, 4), False),
    (5, datetime.date(2026, 1, 25), False),
    (6, datetime.date(2026, 2, 15), False),
]


class Command(BaseCommand):
    help = 'Seed realistic sample data for Maharashtra SSC 10th Board Exam Practice Test Dashboard.'

    @transaction.atomic
    def handle(self, *args, **options):
        rng = random.Random(202510)

        # 1. School
        school, _ = School.objects.get_or_create(
            code='MH-SSC-101',
            defaults={
                'name_en': 'Dharmaveer Sambhaji Vidyalay',
                'name_mr': 'धर्मवीर संभाजी विद्यालय',
                'address_en': 'Shivajinagar, Pune, Maharashtra - 411005',
                'address_mr': 'शिवाजीनगर, पुणे, महाराष्ट्र - ४११००५',
                'target_percentage': Decimal('60.00'),
                'support_threshold': Decimal('45.00'),
                'phone': '020-25531234',
                'email': 'info@shardassc.edu.in',
                'principal_name_en': '',
                'principal_name_mr': '',
            },
        )

        # 2. Academic Year
        academic_year, _ = AcademicYear.objects.get_or_create(
            name='2025-26',
            defaults={
                'start_date': datetime.date(2025, 6, 15),
                'end_date': datetime.date(2026, 4, 30),
                'is_active': True,
            },
        )

        # 3. 9 SSC Subjects
        subjects = []
        for code, en, mr, sen, smr, max_m, pass_m, order in SUBJECTS_DATA:
            subj, _ = Subject.objects.get_or_create(
                code=code,
                defaults={
                    'name_en': en,
                    'name_mr': mr,
                    'short_name_en': sen,
                    'short_name_mr': smr,
                    'default_max_marks': Decimal(str(max_m)),
                    'default_passing_marks': Decimal(str(pass_m)),
                    'display_order': order,
                },
            )
            subjects.append(subj)

        # 4. Teachers / Admin
        admin_user, created = User.objects.get_or_create(
            username='admin',
            defaults={'is_staff': True, 'is_superuser': True, 'first_name': '', 'last_name': ''},
        )
        if created:
            admin_user.set_password('admin123')
            admin_user.save()
        Teacher.objects.get_or_create(
            user=admin_user,
            defaults={
                'school': school,
                'employee_code': 'TCH-001',
                'full_name_en': 'Admin',
                'full_name_mr': 'प्रशासक',
                'designation_en': 'Admin',
                'designation_mr': 'प्रशासक',
                'contact_number': '',
                'preferred_language': 'mr',
            },
        )

        t1_user, created = User.objects.get_or_create(
            username='teacher1',
            defaults={'is_staff': True, 'first_name': '', 'last_name': ''},
        )
        if created:
            t1_user.set_password('teacher123')
            t1_user.save()
        teacher1, _ = Teacher.objects.get_or_create(
            user=t1_user,
            defaults={
                'school': school,
                'employee_code': 'TCH-002',
                'full_name_en': 'Class Teacher',
                'full_name_mr': 'वर्ग शिक्षक',
                'designation_en': 'Class 10 Teacher',
                'designation_mr': 'इयत्ता १० वी वर्ग शिक्षक',
                'contact_number': '',
                'preferred_language': 'mr',
            },
        )

        # 5. Practice Tests 1..6
        tests = []
        for num, exam_date, locked in TEST_DATES:
            test, t_created = PracticeTest.objects.get_or_create(
                school=school,
                academic_year=academic_year,
                test_number=num,
                defaults={
                    'title_en': f'Practice Test {num}',
                    'title_mr': f'सराव चाचणी {num}',
                    'exam_date': exam_date,
                    'is_optional': False,
                    'is_active': True,
                    'is_locked': locked,
                    'locked_by': admin_user if locked else None,
                },
            )
            test.ensure_subject_configs()
            tests.append(test)

        # 6. Students & Marks
        created_marks = 0
        for roll, name_en, name_mr, div, base_pct, trend_step, contact in STUDENTS_DATA:
            username = Student.build_username(academic_year.id, '10', roll)
            st_user, u_created = User.objects.get_or_create(
                username=username,
                defaults={'first_name': name_en[:30]},
            )
            if u_created:
                st_user.set_password('student123')
                st_user.save()

            student, _ = Student.objects.get_or_create(
                academic_year=academic_year,
                class_name='10',
                roll_number=roll,
                defaults={
                    'user': st_user,
                    'student_code': f'STU-2025-{roll:03d}',
                    'full_name': name_en,
                    'full_name_mr': name_mr,
                    'division': div,
                    'school': school,
                    'contact_info': contact,
                    'preferred_language': 'mr',
                },
            )

            # Give each student slight natural subject affinity
            subj_offsets = {
                s.code: rng.uniform(-10, 10) for s in subjects
            }

            for test in tests:
                res, r_created = StudentTestResult.objects.get_or_create(
                    student=student,
                    practice_test=test,
                    defaults={'max_total': test.total_max_marks, 'is_locked': test.is_locked},
                )
                # Avoid overwriting already-populated results if re-run
                if res.subject_marks.exists():
                    continue

                cfg_map = test.get_subject_config_map()

                # Demonstrate realistic edge cases:
                # Roll 11 absent for entire Test 4
                full_absent = (roll == 11 and test.test_number == 4)
                # Roll 14 & 15 pending for Test 6
                full_pending = (roll in (14, 15) and test.test_number == 6)

                for subj in subjects:
                    cfg = cfg_map[subj.id]
                    if full_pending:
                        status = SubjectMarks.STATUS_PENDING
                        marks = None
                    elif full_absent or (roll == 5 and test.test_number == 3 and subj.code == 'history'):
                        status = SubjectMarks.STATUS_ABSENT
                        marks = None
                    else:
                        expected_pct = base_pct + (test.test_number - 1) * trend_step + subj_offsets[subj.code] + rng.uniform(-5, 5)
                        expected_pct = max(20.0, min(97.0, expected_pct))
                        raw_marks = round((expected_pct / 100.0) * float(cfg.max_marks))
                        raw_marks = max(0, min(int(cfg.max_marks), raw_marks))
                        status = SubjectMarks.STATUS_EVALUATED
                        marks = Decimal(str(raw_marks))

                    SubjectMarks.objects.create(
                        result=res,
                        subject=subj,
                        marks_obtained=marks,
                        max_marks=cfg.max_marks,
                        status=status,
                        entered_by=t1_user,
                    )
                    if status == SubjectMarks.STATUS_EVALUATED:
                        created_marks += 1

                res.recalculate(save=True)

            # Seed sample encouraging teacher remarks
            if roll == 1:
                TeacherRemarks.objects.get_or_create(
                    student=student,
                    practice_test=None,
                    defaults={
                        'teacher': teacher1,
                        'remark_mr': 'आरवने सर्व सराव चाचण्यांमध्ये अतिशय सातत्यपूर्ण प्रगती केली आहे. गणित व विज्ञानात उत्तम पकड आहे. असाच सराव सुरू ठेवा!',
                        'remark_en': 'Aarav has shown consistent improvement across all practice tests. Strong grasp in Math and Science. Keep up the great effort!',
                    },
                )
            elif roll == 5:
                TeacherRemarks.objects.get_or_create(
                    student=student,
                    practice_test=None,
                    defaults={
                        'teacher': teacher1,
                        'remark_mr': 'ओंकारच्या गुणांमध्ये हळूहळू चांगली वाढ होत आहे. गणित आणि इंग्रजीचा दररोज अतिरिक्त सराव केल्यास आणखी चांगला निकाल लागेल.',
                        'remark_en': 'Omkar is steadily improving! Daily extra practice in Mathematics and English will boost his board exam score further.',
                    },
                )
            elif roll == 7:
                TeacherRemarks.objects.get_or_create(
                    student=student,
                    practice_test=None,
                    defaults={
                        'teacher': teacher1,
                        'remark_mr': 'सिद्धार्थने मागील चाचण्यांमधील चुका तपासून शांतपणे उजळणी करावी. विज्ञान आणि इतिहासासाठी वर्ग शिक्षकांचे मार्गदर्शन घ्या.',
                        'remark_en': 'Siddharth should review mistakes from recent tests calmly. Feel free to approach the class teacher for Science and History revision.',
                    },
                )

        # Sample audit trail entries if none exist yet
        if not MarksAuditLog.objects.exists() and tests:
            sample_student = Student.objects.order_by('roll_number').first()
            first_subj = subjects[0]
            MarksAuditLog.objects.create(
                student=sample_student,
                practice_test=tests[0],
                subject=first_subj,
                action='lock',
                changed_by=admin_user,
                note='Initial verification lock completed for Practice Tests 1-3.',
            )
            MarksAuditLog.objects.create(
                student=sample_student,
                practice_test=tests[3],
                subject=first_subj,
                action='update',
                old_marks=Decimal('61.00'),
                new_marks=Decimal('64.00'),
                old_status='evaluated',
                new_status='evaluated',
                changed_by=t1_user,
                note='Re-totalling correction verified.',
            )

        self.stdout.write(self.style.SUCCESS(
            f'Successfully seeded: 1 School, 1 Academic Year, {len(subjects)} Subjects, '
            f'2 Teachers/Admin, {len(tests)} Practice Tests, {len(STUDENTS_DATA)} Students, '
            f'{created_marks} new subject marks records.'
        ))
        self.stdout.write('Sample Credentials:')
        self.stdout.write('  Admin/Teacher : admin / admin123')
        self.stdout.write('  Teacher       : teacher1 / teacher123')
        self.stdout.write('  Students      : Roll Number 1..15 / student123')
