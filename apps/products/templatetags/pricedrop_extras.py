"""Small display helpers used across the PriceDrop templates."""
from decimal import Decimal, InvalidOperation

from django import template
from django.utils.safestring import mark_safe

register = template.Library()


@register.filter
def rupees(value):
    """Format a number as Indian currency, e.g. 79999 -> ₹79,999."""
    if value in (None, ""):
        return "—"
    try:
        amount = Decimal(str(value))
    except (InvalidOperation, TypeError):
        return "—"
    whole = int(amount.quantize(Decimal("1")))
    digits = str(abs(whole))
    if len(digits) > 3:                      # Indian grouping: 12,34,567
        head, tail = digits[:-3], digits[-3:]
        parts = []
        while len(head) > 2:
            parts.insert(0, head[-2:])
            head = head[:-2]
        if head:
            parts.insert(0, head)
        digits = ",".join(parts + [tail])
    sign = "-" if whole < 0 else ""
    return mark_safe(f"{sign}&#8377;{digits}")


@register.filter
def stars(rating):
    """Render a 5-star rating with Font Awesome icons."""
    try:
        value = float(rating or 0)
    except (TypeError, ValueError):
        value = 0.0
    full = int(value)
    half = 1 if value - full >= 0.5 else 0
    empty = 5 - full - half
    html = '<i class="fa-solid fa-star"></i>' * full
    html += '<i class="fa-solid fa-star-half-stroke"></i>' * half
    html += '<i class="fa-regular fa-star"></i>' * empty
    return mark_safe(html)


@register.filter
def percent_of(part, whole):
    """Percentage of `part` within `whole`, used for simple progress bars."""
    try:
        part, whole = float(part or 0), float(whole or 0)
    except (TypeError, ValueError):
        return 0
    return 0 if whole <= 0 else min(round(part / whole * 100), 100)


@register.simple_tag(takes_context=True)
def url_replace(context, **kwargs):
    """Rebuild the current querystring with some parameters replaced."""
    query = context["request"].GET.copy()
    for key, value in kwargs.items():
        if value in (None, ""):
            query.pop(key, None)
        else:
            query[key] = value
    query.pop("page", None)
    return query.urlencode()


@register.filter
def jsonify(value):
    """Safely dump a Python list/dict into a template attribute as JSON."""
    import json

    return mark_safe(json.dumps(value, default=str).replace("'", "&#39;"))
