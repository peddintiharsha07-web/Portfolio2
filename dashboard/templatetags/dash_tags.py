from django import template

register = template.Library()


@register.filter
def getfield(form, name):
    return form[name]


@register.filter
def is_file(field):
    return field.field.widget.__class__.__name__ in ("ClearableFileInput", "FileInput")


@register.filter
def is_check(field):
    return field.field.widget.__class__.__name__ == "CheckboxInput"


@register.filter
def file_url(field):
    v = field.value()
    try:
        return v.url if v and hasattr(v, "url") else ""
    except Exception:
        return ""


@register.filter
def pct(value, total):
    try:
        return round(100 * value / total) if total else 0
    except Exception:
        return 0


@register.simple_tag(takes_context=True)
def qs_without(context, *drop):
    """Current query string without the given keys (for pagination / filter links)."""
    q = context["request"].GET.copy()
    for k in drop:
        q.pop(k, None)
    s = q.urlencode()
    return s + "&" if s else ""
