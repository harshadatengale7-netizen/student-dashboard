from django import template
from dashboard.translations import translate

register = template.Library()


@register.filter
def get_item(mapping, key):
    if isinstance(mapping, dict):
        return mapping.get(key)
    return None


@register.filter
def localized_name(obj, lang='mr'):
    if obj is None:
        return ''
    if hasattr(obj, 'get_name'):
        return obj.get_name(lang)
    return str(obj)


@register.filter
def localized_title(obj, lang='mr'):
    if obj is None:
        return ''
    if hasattr(obj, 'get_title'):
        return obj.get_title(lang)
    return str(obj)


@register.filter
def localized_short(obj, lang='mr'):
    if obj is None:
        return ''
    if hasattr(obj, 'get_short_name'):
        return obj.get_short_name(lang)
    return str(obj)


@register.filter
def localized_remark(obj, lang='mr'):
    if obj is None:
        return ''
    if hasattr(obj, 'get_remark'):
        return obj.get_remark(lang)
    return str(obj)


@register.filter
def tr_status(status, lang='mr'):
    key_map = {
        'pending': 'status_pending',
        'partial': 'status_partial',
        'absent': 'status_absent',
        'evaluated': 'status_evaluated',
    }
    return translate(key_map.get(status, 'status_pending'), lang)


@register.filter
def tr_grade(grade, lang='mr'):
    if not grade:
        return '—'
    return translate(f'grade_{grade}', lang)


@register.filter
def tr_trend(trend, lang='mr'):
    return translate(f'trend_{trend}', lang)


@register.filter
def tr_action(action, lang='mr'):
    return translate(f'action_{action}', lang)


@register.filter
def fmt_num(value):
    """Format Decimal cleanly without trailing .00."""
    if value is None or value == '':
        return '—'
    try:
        num = float(value)
        if num == int(num):
            return str(int(num))
        return f'{num:.2f}'.rstrip('0').rstrip('.')
    except (TypeError, ValueError):
        return str(value)


@register.filter
def fmt_pct(value):
    if value is None or value == '':
        return '—'
    try:
        return f'{float(value):.1f}%'
    except (TypeError, ValueError):
        return str(value)


@register.filter
def score_class(pct, threshold=45):
    """Return CSS tone class for a percentage."""
    if pct is None or pct == '':
        return 'score-none'
    try:
        v = float(pct)
    except (TypeError, ValueError):
        return 'score-none'
    if v >= 75:
        return 'score-high'
    if v >= 60:
        return 'score-good'
    if v >= float(threshold):
        return 'score-mid'
    return 'score-low'
