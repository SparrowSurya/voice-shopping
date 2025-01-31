from django import template

register = template.Library()

@register.filter(name="try_int")
def try_int(value):
    """Convert float to int if it has no decimal part."""
    try:
        float_value = float(value)
        return int(float_value) if float_value.is_integer() else float_value
    except (ValueError, TypeError):
        return value
