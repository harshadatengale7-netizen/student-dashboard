from django.contrib import admin
from .models import (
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


@admin.register(School)
class SchoolAdmin(admin.ModelAdmin):
    list_display = ('name_en', 'name_mr', 'code', 'target_percentage', 'support_threshold')


@admin.register(AcademicYear)
class AcademicYearAdmin(admin.ModelAdmin):
    list_display = ('name', 'start_date', 'end_date', 'is_active')
    list_filter = ('is_active',)


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ('display_order', 'code', 'name_en', 'name_mr', 'default_max_marks', 'default_passing_marks')
    ordering = ('display_order',)


@admin.register(Teacher)
class TeacherAdmin(admin.ModelAdmin):
    list_display = ('full_name_en', 'user', 'school', 'designation_en', 'preferred_language')


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('roll_number', 'student_code', 'full_name', 'class_name', 'division', 'academic_year', 'is_active')
    list_filter = ('academic_year', 'class_name', 'division', 'is_active')
    search_fields = ('student_code', 'full_name', 'full_name_mr', 'roll_number')


class TestSubjectConfigInline(admin.TabularInline):
    model = TestSubjectConfig
    extra = 0


@admin.register(PracticeTest)
class PracticeTestAdmin(admin.ModelAdmin):
    list_display = ('test_number', 'title_en', 'academic_year', 'exam_date', 'is_optional', 'is_locked')
    list_filter = ('academic_year', 'is_locked', 'is_optional')
    inlines = [TestSubjectConfigInline]


class SubjectMarksInline(admin.TabularInline):
    model = SubjectMarks
    extra = 0


@admin.register(StudentTestResult)
class StudentTestResultAdmin(admin.ModelAdmin):
    list_display = ('student', 'practice_test', 'total_obtained', 'max_total', 'percentage', 'grade', 'result_status')
    list_filter = ('practice_test', 'result_status', 'grade')
    search_fields = ('student__full_name', 'student__roll_number')
    inlines = [SubjectMarksInline]


@admin.register(TeacherRemarks)
class TeacherRemarksAdmin(admin.ModelAdmin):
    list_display = ('student', 'practice_test', 'teacher', 'updated_at')


@admin.register(MarksAuditLog)
class MarksAuditLogAdmin(admin.ModelAdmin):
    list_display = ('created_at', 'action', 'practice_test', 'student', 'subject', 'old_marks', 'new_marks', 'changed_by')
    list_filter = ('action', 'practice_test')
    search_fields = ('student__full_name', 'note')
