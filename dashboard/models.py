from decimal import Decimal, ROUND_HALF_UP
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from django.utils import timezone


def compute_ssc_grade(percentage):
    """Return Maharashtra SSC-style grade code from a percentage value."""
    if percentage is None:
        return ''
    pct = Decimal(str(percentage))
    if pct >= Decimal('75'):
        return 'A+'  # Distinction
    if pct >= Decimal('60'):
        return 'A'   # First Class
    if pct >= Decimal('45'):
        return 'B'   # Second Class
    if pct >= Decimal('35'):
        return 'C'   # Pass Class
    return 'D'       # Needs Support


class School(models.Model):
    name_en = models.CharField(max_length=200)
    name_mr = models.CharField(max_length=200)
    code = models.CharField(max_length=40, unique=True, default='SSC-SCH-01')
    address_en = models.CharField(max_length=300, blank=True)
    address_mr = models.CharField(max_length=300, blank=True)
    target_percentage = models.DecimalField(
        max_digits=5, decimal_places=2, default=Decimal('60.00'),
        validators=[MinValueValidator(Decimal('1.00')), MaxValueValidator(Decimal('100.00'))],
    )
    support_threshold = models.DecimalField(
        max_digits=5, decimal_places=2, default=Decimal('45.00'),
        validators=[MinValueValidator(Decimal('1.00')), MaxValueValidator(Decimal('100.00'))],
    )
    phone = models.CharField(max_length=30, blank=True)
    email = models.EmailField(blank=True)
    principal_name_en = models.CharField(max_length=150, blank=True)
    principal_name_mr = models.CharField(max_length=150, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name_en']

    def __str__(self):
        return f'{self.name_en} ({self.code})'

    def get_name(self, lang='mr'):
        return self.name_mr if lang == 'mr' and self.name_mr else self.name_en

    def get_address(self, lang='mr'):
        return self.address_mr if lang == 'mr' and self.address_mr else self.address_en

    def get_principal_name(self, lang='mr'):
        return self.principal_name_mr if lang == 'mr' and self.principal_name_mr else self.principal_name_en


class AcademicYear(models.Model):
    name = models.CharField(max_length=20, unique=True, help_text='e.g. 2025-26')
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    is_active = models.BooleanField(default=False)

    class Meta:
        ordering = ['-name']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if self.is_active:
            AcademicYear.objects.exclude(pk=self.pk).filter(is_active=True).update(is_active=False)


class Subject(models.Model):
    code = models.CharField(max_length=30, unique=True)
    name_en = models.CharField(max_length=100)
    name_mr = models.CharField(max_length=100)
    short_name_en = models.CharField(max_length=20)
    short_name_mr = models.CharField(max_length=20)
    default_max_marks = models.DecimalField(
        max_digits=6, decimal_places=2, default=Decimal('40.00'),
        validators=[MinValueValidator(Decimal('1.00'))],
    )
    default_passing_marks = models.DecimalField(
        max_digits=6, decimal_places=2, default=Decimal('14.00'),
        validators=[MinValueValidator(Decimal('0.00'))],
    )
    display_order = models.PositiveSmallIntegerField(default=1)

    class Meta:
        ordering = ['display_order', 'id']

    def __str__(self):
        return f'{self.name_en} ({self.default_max_marks:g})'

    def get_name(self, lang='mr'):
        return self.name_mr if lang == 'mr' and self.name_mr else self.name_en

    def get_short_name(self, lang='mr'):
        return self.short_name_mr if lang == 'mr' and self.short_name_mr else self.short_name_en


class Teacher(models.Model):
    LANGUAGE_CHOICES = [('mr', 'Marathi'), ('en', 'English')]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='teacher_profile')
    school = models.ForeignKey(School, on_delete=models.CASCADE, related_name='teachers')
    employee_code = models.CharField(max_length=30, unique=True, blank=True)
    full_name_en = models.CharField(max_length=150)
    full_name_mr = models.CharField(max_length=150, blank=True)
    designation_en = models.CharField(max_length=100, default='Class Teacher')
    designation_mr = models.CharField(max_length=100, default='वर्ग शिक्षक')
    contact_number = models.CharField(max_length=30, blank=True)
    preferred_language = models.CharField(max_length=5, choices=LANGUAGE_CHOICES, default='mr')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['full_name_en']

    def __str__(self):
        return f'{self.full_name_en} ({self.user.username})'

    def get_name(self, lang='mr'):
        return self.full_name_mr if lang == 'mr' and self.full_name_mr else self.full_name_en

    def get_designation(self, lang='mr'):
        return self.designation_mr if lang == 'mr' and self.designation_mr else self.designation_en


class Student(models.Model):
    LANGUAGE_CHOICES = [('mr', 'Marathi'), ('en', 'English')]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='student_profile')
    student_code = models.CharField(max_length=40, unique=True)
    roll_number = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    full_name = models.CharField(max_length=150, blank=True)
    full_name_mr = models.CharField(max_length=150, blank=True)
    class_name = models.CharField(max_length=20, default='10')
    division = models.CharField(max_length=10, default='A')
    school = models.ForeignKey(School, on_delete=models.CASCADE, related_name='students')
    academic_year = models.ForeignKey(AcademicYear, on_delete=models.CASCADE, related_name='students')
    contact_info = models.CharField(max_length=120, blank=True)
    preferred_language = models.CharField(max_length=5, choices=LANGUAGE_CHOICES, default='mr')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['roll_number', 'full_name']
        constraints = [
            models.UniqueConstraint(
                fields=['academic_year', 'class_name', 'roll_number'],
                name='unique_roll_per_class_year',
            ),
        ]

    def __str__(self):
        label = self.full_name or self.full_name_mr or '—'
        return f'Roll {self.roll_number} - {label} ({self.class_name}-{self.division})'

    def get_name(self, lang='mr'):
        return self.full_name_mr if lang == 'mr' and self.full_name_mr else self.full_name

    @staticmethod
    def build_username(academic_year_id, class_name, roll_number):
        clean_class = ''.join(ch for ch in str(class_name).lower() if ch.isalnum()) or '10'
        return f'stu_{academic_year_id}_{clean_class}_{int(roll_number)}'

    def clean(self):
        super().clean()
        if self.academic_year_id and self.class_name and self.roll_number:
            qs = Student.objects.filter(
                academic_year_id=self.academic_year_id,
                class_name=self.class_name,
                roll_number=self.roll_number,
            )
            if self.pk:
                qs = qs.exclude(pk=self.pk)
            if qs.exists():
                raise ValidationError({
                    'roll_number': 'A student with this roll number already exists in the same class and academic year.'
                })


class PracticeTest(models.Model):
    school = models.ForeignKey(School, on_delete=models.CASCADE, related_name='practice_tests')
    academic_year = models.ForeignKey(AcademicYear, on_delete=models.CASCADE, related_name='practice_tests')
    test_number = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(20)])
    title_en = models.CharField(max_length=120)
    title_mr = models.CharField(max_length=120)
    exam_date = models.DateField(null=True, blank=True)
    is_optional = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    is_locked = models.BooleanField(default=False)
    locked_by = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, related_name='locked_tests')
    locked_at = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['test_number']
        constraints = [
            models.UniqueConstraint(
                fields=['school', 'academic_year', 'test_number'],
                name='unique_test_number_per_school_year',
            ),
        ]

    def __str__(self):
        return f'{self.title_en} ({self.academic_year.name})'

    def get_title(self, lang='mr'):
        return self.title_mr if lang == 'mr' and self.title_mr else self.title_en

    def ensure_subject_configs(self):
        """Ensure every Subject has a configurable TestSubjectConfig for this test."""
        existing = set(self.subject_configs.values_list('subject_id', flat=True))
        to_create = []
        for subject in Subject.objects.all():
            if subject.id not in existing:
                to_create.append(
                    TestSubjectConfig(
                        practice_test=self,
                        subject=subject,
                        max_marks=subject.default_max_marks,
                        passing_marks=subject.default_passing_marks,
                    )
                )
        if to_create:
            TestSubjectConfig.objects.bulk_create(to_create)

    def get_subject_config_map(self):
        self.ensure_subject_configs()
        return {
            cfg.subject_id: cfg
            for cfg in self.subject_configs.select_related('subject').order_by('subject__display_order')
        }

    @property
    def total_max_marks(self):
        self.ensure_subject_configs()
        total = self.subject_configs.aggregate(total=models.Sum('max_marks'))['total']
        return total if total is not None else Decimal('0.00')

    def lock(self, user):
        self.is_locked = True
        self.locked_by = user
        self.locked_at = timezone.now()
        self.save(update_fields=['is_locked', 'locked_by', 'locked_at'])
        self.student_results.update(is_locked=True)

    def reopen(self):
        self.is_locked = False
        self.locked_by = None
        self.locked_at = None
        self.save(update_fields=['is_locked', 'locked_by', 'locked_at'])
        self.student_results.update(is_locked=False)


class TestSubjectConfig(models.Model):
    practice_test = models.ForeignKey(PracticeTest, on_delete=models.CASCADE, related_name='subject_configs')
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='test_configs')
    max_marks = models.DecimalField(
        max_digits=6, decimal_places=2,
        validators=[MinValueValidator(Decimal('1.00'))],
    )
    passing_marks = models.DecimalField(
        max_digits=6, decimal_places=2, default=Decimal('0.00'),
        validators=[MinValueValidator(Decimal('0.00'))],
    )

    class Meta:
        ordering = ['subject__display_order']
        constraints = [
            models.UniqueConstraint(
                fields=['practice_test', 'subject'],
                name='unique_subject_config_per_test',
            ),
        ]

    def __str__(self):
        return f'{self.practice_test.title_en} - {self.subject.name_en}: {self.max_marks:g}'

    def clean(self):
        super().clean()
        if self.passing_marks is not None and self.max_marks is not None and self.passing_marks > self.max_marks:
            raise ValidationError({'passing_marks': 'Passing marks cannot exceed maximum marks.'})


class StudentTestResult(models.Model):
    STATUS_PENDING = 'pending'
    STATUS_PARTIAL = 'partial'
    STATUS_ABSENT = 'absent'
    STATUS_EVALUATED = 'evaluated'

    RESULT_STATUS_CHOICES = [
        (STATUS_PENDING, 'Pending'),
        (STATUS_PARTIAL, 'In Progress'),
        (STATUS_ABSENT, 'Absent'),
        (STATUS_EVALUATED, 'Evaluated'),
    ]

    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='test_results')
    practice_test = models.ForeignKey(PracticeTest, on_delete=models.CASCADE, related_name='student_results')
    total_obtained = models.DecimalField(max_digits=7, decimal_places=2, null=True, blank=True)
    max_total = models.DecimalField(max_digits=7, decimal_places=2, default=Decimal('0.00'))
    percentage = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    grade = models.CharField(max_length=5, blank=True)
    result_status = models.CharField(max_length=15, choices=RESULT_STATUS_CHOICES, default=STATUS_PENDING)
    evaluated_count = models.PositiveSmallIntegerField(default=0)
    absent_count = models.PositiveSmallIntegerField(default=0)
    pending_count = models.PositiveSmallIntegerField(default=0)
    passed_all_subjects = models.BooleanField(null=True, blank=True)
    is_locked = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['practice_test__test_number', 'student__roll_number']
        constraints = [
            models.UniqueConstraint(
                fields=['student', 'practice_test'],
                name='unique_result_per_student_test',
            ),
        ]

    def __str__(self):
        return f'{self.student.full_name} - {self.practice_test.title_en} ({self.result_status})'

    def recalculate(self, save=True):
        """
        Recalculate totals, percentage, grade, and status WITHOUT treating
        missing/pending marks as zero.
        """
        config_map = self.practice_test.get_subject_config_map()
        expected_subjects = len(config_map)
        total_max = sum((cfg.max_marks for cfg in config_map.values()), Decimal('0.00'))

        marks_qs = list(self.subject_marks.select_related('subject'))
        marks_by_subject = {m.subject_id: m for m in marks_qs}

        evaluated_sum = Decimal('0.00')
        eval_cnt = 0
        absent_cnt = 0
        pending_cnt = 0
        passed_all = True

        for subj_id, cfg in config_map.items():
            mark = marks_by_subject.get(subj_id)
            if mark is None or mark.status == SubjectMarks.STATUS_PENDING:
                pending_cnt += 1
                passed_all = False
            elif mark.status == SubjectMarks.STATUS_ABSENT:
                absent_cnt += 1
                passed_all = False
            elif mark.status == SubjectMarks.STATUS_EVALUATED and mark.marks_obtained is not None:
                eval_cnt += 1
                evaluated_sum += mark.marks_obtained
                if mark.marks_obtained < cfg.passing_marks:
                    passed_all = False
            else:
                pending_cnt += 1
                passed_all = False

        self.max_total = total_max
        self.evaluated_count = eval_cnt
        self.absent_count = absent_cnt
        self.pending_count = pending_cnt
        self.is_locked = self.practice_test.is_locked

        if expected_subjects == 0 or (eval_cnt == 0 and absent_cnt == 0):
            self.result_status = self.STATUS_PENDING
            self.total_obtained = None
            self.percentage = None
            self.grade = ''
            self.passed_all_subjects = None
        elif absent_cnt == expected_subjects:
            self.result_status = self.STATUS_ABSENT
            self.total_obtained = None
            self.percentage = None
            self.grade = 'AB'
            self.passed_all_subjects = False
        elif pending_cnt > 0:
            # Partially entered: keep evaluated total visible but DO NOT treat pending subjects as zero!
            self.result_status = self.STATUS_PARTIAL
            self.total_obtained = evaluated_sum if eval_cnt > 0 else None
            self.percentage = None
            self.grade = ''
            self.passed_all_subjects = None
        else:
            # Complete: every subject is either evaluated or explicitly absent
            self.result_status = self.STATUS_EVALUATED
            self.total_obtained = evaluated_sum
            if total_max > 0:
                pct = (evaluated_sum / total_max) * Decimal('100')
                self.percentage = pct.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
            else:
                self.percentage = Decimal('0.00')
            self.grade = compute_ssc_grade(self.percentage)
            self.passed_all_subjects = passed_all

        if save:
            self.save()
        return self


class SubjectMarks(models.Model):
    STATUS_PENDING = 'pending'
    STATUS_ABSENT = 'absent'
    STATUS_EVALUATED = 'evaluated'

    STATUS_CHOICES = [
        (STATUS_PENDING, 'Pending'),
        (STATUS_ABSENT, 'Absent'),
        (STATUS_EVALUATED, 'Evaluated'),
    ]

    result = models.ForeignKey(StudentTestResult, on_delete=models.CASCADE, related_name='subject_marks')
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='student_marks')
    marks_obtained = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    max_marks = models.DecimalField(
        max_digits=6, decimal_places=2,
        validators=[MinValueValidator(Decimal('1.00'))],
    )
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default=STATUS_PENDING)
    entered_by = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, related_name='entered_marks')
    entered_by_name = models.CharField(max_length=150, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['subject__display_order']
        constraints = [
            models.UniqueConstraint(
                fields=['result', 'subject'],
                name='unique_subject_mark_per_result',
            ),
        ]

    def __str__(self):
        val = self.marks_obtained if self.status == self.STATUS_EVALUATED else self.status
        return f'{self.result.student.full_name} | {self.subject.name_en}: {val}/{self.max_marks:g}'

    @property
    def percentage(self):
        if self.status == self.STATUS_EVALUATED and self.marks_obtained is not None and self.max_marks > 0:
            return ((self.marks_obtained / self.max_marks) * Decimal('100')).quantize(
                Decimal('0.01'), rounding=ROUND_HALF_UP
            )
        return None

    def clean(self):
        super().clean()
        if self.status == self.STATUS_EVALUATED:
            if self.marks_obtained is None:
                raise ValidationError({'marks_obtained': 'Marks are required when status is Evaluated.'})
            if self.marks_obtained < Decimal('0'):
                raise ValidationError({'marks_obtained': 'Marks cannot be negative.'})
            if self.max_marks is not None and self.marks_obtained > self.max_marks:
                raise ValidationError({
                    'marks_obtained': f'Marks ({self.marks_obtained:g}) cannot exceed maximum marks ({self.max_marks:g}).'
                })
        else:
            self.marks_obtained = None


class TeacherRemarks(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='teacher_remarks')
    practice_test = models.ForeignKey(
        PracticeTest, null=True, blank=True, on_delete=models.CASCADE, related_name='teacher_remarks',
        help_text='Leave blank for overall report card remarks.',
    )
    teacher = models.ForeignKey(Teacher, null=True, blank=True, on_delete=models.SET_NULL, related_name='remarks_written')
    remark_mr = models.TextField(blank=True)
    remark_en = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-updated_at']

    def __str__(self):
        scope = self.practice_test.title_en if self.practice_test else 'Overall'
        return f'Remark for {self.student.full_name} ({scope})'

    def get_remark(self, lang='mr'):
        if lang == 'mr':
            return self.remark_mr or self.remark_en
        return self.remark_en or self.remark_mr


class MarksAuditLog(models.Model):
    ACTION_CHOICES = [
        ('create', 'Created'),
        ('update', 'Updated'),
        ('import', 'Imported'),
        ('lock', 'Locked'),
        ('reopen', 'Reopened'),
        ('delete', 'Deleted'),
    ]

    subject_mark = models.ForeignKey(
        SubjectMarks, null=True, blank=True, on_delete=models.SET_NULL, related_name='audit_logs'
    )
    student = models.ForeignKey(Student, null=True, blank=True, on_delete=models.CASCADE, related_name='audit_logs')
    practice_test = models.ForeignKey(
        PracticeTest, null=True, blank=True, on_delete=models.CASCADE, related_name='audit_logs'
    )
    subject = models.ForeignKey(Subject, null=True, blank=True, on_delete=models.SET_NULL, related_name='audit_logs')
    action = models.CharField(max_length=15, choices=ACTION_CHOICES)
    old_marks = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    new_marks = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    old_status = models.CharField(max_length=15, blank=True)
    new_status = models.CharField(max_length=15, blank=True)
    changed_by = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, related_name='marks_changes')
    changed_by_name = models.CharField(max_length=150, blank=True)
    note = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.action} | {self.practice_test} | {self.student} | {self.created_at:%Y-%m-%d %H:%M}'
