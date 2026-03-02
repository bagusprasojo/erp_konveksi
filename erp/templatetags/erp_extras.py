from __future__ import annotations

from decimal import Decimal

from django import template

register = template.Library()


@register.filter
def attr(obj, name: str):
    if obj is None:
        return ""
    if hasattr(obj, "fields") and name in getattr(obj, "fields", {}):
        try:
            return obj[name]
        except Exception:
            return ""
    return getattr(obj, name, "")


@register.filter
def rupiah(value):
    try:
        number = Decimal(value)
    except Exception:
        return value
    return f"Rp {number:,.0f}".replace(",", ".")
