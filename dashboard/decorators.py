from functools import wraps
from django.contrib import messages
from django.shortcuts import redirect
from .translations import translate


def get_user_role(user):
    if not user.is_authenticated:
        return None
    if hasattr(user, 'teacher_profile') or user.is_superuser:
        return 'teacher'
    if hasattr(user, 'student_profile'):
        return 'student'
    return None


def student_required(view_func):
    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('student_login')
        if not hasattr(request.user, 'student_profile'):
            lang = request.session.get('lang', 'mr')
            messages.error(request, translate('err_student_only', lang))
            if get_user_role(request.user) == 'teacher':
                return redirect('teacher_dashboard')
            return redirect('student_login')
        return view_func(request, *args, **kwargs)
    return _wrapped


def teacher_required(view_func):
    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('teacher_login')
        if get_user_role(request.user) != 'teacher':
            lang = request.session.get('lang', 'mr')
            messages.error(request, translate('err_teacher_only', lang))
            if hasattr(request.user, 'student_profile'):
                return redirect('student_dashboard')
            return redirect('teacher_login')
        return view_func(request, *args, **kwargs)
    return _wrapped
