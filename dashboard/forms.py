from decimal import Decimal
from django import forms
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from .models import AcademicYear, PracticeTest, School, Student, TeacherRemarks
from .translations import translate


class StudentLoginForm(forms.Form):
    roll_number = forms.IntegerField(min_value=1)
    class_name = forms.CharField(max_length=20, initial='10', required=False)
    academic_year = forms.ModelChoiceField(
        queryset=AcademicYear.objects.all(),
        required=False,
        empty_label=None,
    )
    password = forms.CharField(widget=forms.PasswordInput)

    def __init__(self, *args, **kwargs):
        self.lang = kwargs.pop('lang', 'mr')
        super().__init__(*args, **kwargs)
        active = AcademicYear.objects.filter(is_active=True).first()
        if active and not self.initial.get('academic_year'):
            self.initial['academic_year'] = active
        for name, field in self.fields.items():
            css = 'form-select' if isinstance(field.widget, forms.Select) else 'form-control'
            field.widget.attrs.setdefault('class', css)


class TeacherLoginForm(forms.Form):
    username = forms.CharField(max_length=150)
    password = forms.CharField(widget=forms.PasswordInput)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({'class': 'form-control', 'autocomplete': 'username'})
        self.fields['password'].widget.attrs.update({'class': 'form-control', 'autocomplete': 'current-password'})


class TeacherRegisterForm(forms.Form):
    full_name = forms.CharField(max_length=150)
    full_name_mr = forms.CharField(max_length=150, required=False)
    username = forms.CharField(max_length=150)
    password = forms.CharField(min_length=6, widget=forms.PasswordInput)
    confirm_password = forms.CharField(min_length=6, widget=forms.PasswordInput)

    def __init__(self, *args, lang='mr', **kwargs):
        self.lang = lang
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            field.widget.attrs.update({'class': 'form-control'})
        self.fields['username'].widget.attrs.update({'autocomplete': 'username'})
        self.fields['password'].widget.attrs.update({'autocomplete': 'new-password'})
        self.fields['confirm_password'].widget.attrs.update({'autocomplete': 'new-password'})

    def clean_username(self):
        username = (self.cleaned_data.get('username') or '').strip()
        if not username:
            msg = 'वापरकर्ता नाव आवश्यक आहे.' if self.lang == 'mr' else 'Username is required.'
            raise ValidationError(msg)
        if ' ' in username:
            msg = 'वापरकर्ता नावामध्ये रिकामी जागा (space) नको.' if self.lang == 'mr' else 'Username cannot contain spaces.'
            raise ValidationError(msg)
        if User.objects.filter(username__iexact=username).exists():
            msg = 'हे वापरकर्ता नाव आधीच घेतले आहे. कृपया दुसरे नाव निवडा.' if self.lang == 'mr' else 'This username is already taken. Please choose another.'
            raise ValidationError(msg)
        return username

    def clean(self):
        cleaned = super().clean()
        p1 = cleaned.get('password')
        p2 = cleaned.get('confirm_password')
        if p1 and p2 and p1 != p2:
            msg = 'दोन्ही पासवर्ड जुळत नाहीत.' if self.lang == 'mr' else 'Passwords do not match.'
            self.add_error('confirm_password', msg)
        return cleaned


class CustomPasswordChangeForm(forms.Form):
    current_password = forms.CharField(widget=forms.PasswordInput)
    new_password = forms.CharField(min_length=6, widget=forms.PasswordInput)
    confirm_password = forms.CharField(min_length=6, widget=forms.PasswordInput)

    def __init__(self, user, *args, lang='mr', **kwargs):
        self.user = user
        self.lang = lang
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update({'class': 'form-control'})

    def clean_current_password(self):
        cur = self.cleaned_data.get('current_password')
        if not self.user.check_password(cur):
            msg = 'सध्याचा पासवर्ड चुकीचा आहे.' if self.lang == 'mr' else 'Current password is incorrect.'
            raise ValidationError(msg)
        return cur

    def clean(self):
        cleaned = super().clean()
        p1 = cleaned.get('new_password')
        p2 = cleaned.get('confirm_password')
        if p1 and p2 and p1 != p2:
            msg = 'दोन्ही नवीन पासवर्ड जुळत नाहीत.' if self.lang == 'mr' else 'New passwords do not match.'
            raise ValidationError(msg)
        return cleaned


class StudentForm(forms.ModelForm):
    password = forms.CharField(
        required=False,
        min_length=6,
        widget=forms.PasswordInput(render_value=False),
    )

    class Meta:
        model = Student
        fields = [
            'roll_number',
            'full_name',
            'full_name_mr',
            'class_name',
            'division',
            'academic_year',
            'school',
            'contact_info',
            'is_active',
        ]

    def __init__(self, *args, lang='mr', is_create=False, **kwargs):
        self.lang = lang
        self.is_create = is_create
        super().__init__(*args, **kwargs)
        if is_create:
            self.fields['password'].required = True
            active_yr = AcademicYear.objects.filter(is_active=True).first()
            school = School.objects.first()
            if active_yr and not self.initial.get('academic_year'):
                self.initial['academic_year'] = active_yr
            if school and not self.initial.get('school'):
                self.initial['school'] = school
        for name, field in self.fields.items():
            if isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs.update({'class': 'form-check-input'})
            elif isinstance(field.widget, forms.Select):
                field.widget.attrs.update({'class': 'form-select'})
            else:
                field.widget.attrs.update({'class': 'form-control'})

    def clean_division(self):
        return (self.cleaned_data.get('division') or 'A').strip().upper()

    def clean_class_name(self):
        return (self.cleaned_data.get('class_name') or '10').strip()

    def clean(self):
        cleaned = super().clean()
        yr = cleaned.get('academic_year')
        cls_name = cleaned.get('class_name')
        roll = cleaned.get('roll_number')
        if yr and cls_name and roll:
            qs = Student.objects.filter(academic_year=yr, class_name=cls_name, roll_number=roll)
            if self.instance and self.instance.pk:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                self.add_error('roll_number', translate('msg_duplicate_roll', self.lang))
        return cleaned


class PracticeTestForm(forms.ModelForm):
    class Meta:
        model = PracticeTest
        fields = [
            'test_number',
            'title_en',
            'title_mr',
            'exam_date',
            'academic_year',
            'is_optional',
            'is_active',
            'notes',
        ]
        widgets = {
            'exam_date': forms.DateInput(attrs={'type': 'date'}),
            'notes': forms.Textarea(attrs={'rows': 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            if isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs.update({'class': 'form-check-input'})
            elif isinstance(field.widget, forms.Select):
                field.widget.attrs.update({'class': 'form-select'})
            else:
                field.widget.attrs.update({'class': 'form-control'})


class TeacherRemarkForm(forms.ModelForm):
    class Meta:
        model = TeacherRemarks
        fields = ['practice_test', 'remark_mr', 'remark_en']
        widgets = {
            'remark_mr': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
            'remark_en': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
        }

    def __init__(self, *args, student=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['practice_test'].widget.attrs.update({'class': 'form-select'})
        self.fields['practice_test'].required = False
        if student:
            self.fields['practice_test'].queryset = PracticeTest.objects.filter(
                school=student.school, academic_year=student.academic_year
            ).order_by('test_number')


class SchoolSettingsForm(forms.ModelForm):
    class Meta:
        model = School
        fields = [
            'name_en',
            'name_mr',
            'address_en',
            'address_mr',
            'principal_name_en',
            'principal_name_mr',
            'target_percentage',
            'support_threshold',
            'phone',
            'email',
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update({'class': 'form-control'})


class MarksImportForm(forms.Form):
    file = forms.FileField()

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['file'].widget.attrs.update({'class': 'form-control', 'accept': '.csv,.xlsx'})
