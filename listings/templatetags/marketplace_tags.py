from decimal import Decimal, InvalidOperation

from django import template

register = template.Library()

CATEGORY_ICONS = {
    "cnc-lathe-machines": "bi-cpu",
    "milling-drilling": "bi-tools",
    "hydraulic-presses": "bi-layers-half",
    "packaging-machinery": "bi-box-seam",
    "plastic-injection-molding": "bi-boxes",
    "textile-machinery": "bi-grid-3x3-gap",
    "welding-fabrication": "bi-lightning-charge",
    "material-handling": "bi-truck",
}

CATEGORY_IMAGES = {
    "cnc-lathe-machines": "images/cat_cnc.svg",
    "milling-drilling": "images/cat_cnc.svg",
    "hydraulic-presses": "images/cat_press.svg",
    "packaging-machinery": "images/cat_packaging.svg",
    "plastic-injection-molding": "images/cat_injection.svg",
    "textile-machinery": "images/cat_packaging.svg",
    "welding-fabrication": "images/cat_press.svg",
    "material-handling": "images/cat_injection.svg",
}

CONDITION_BADGES = {
    "EXCELLENT": "umi-badge-excellent",
    "REFURBISHED": "umi-badge-refurbished",
    "GOOD": "umi-badge-good",
    "FAIR": "umi-badge-fair",
}


@register.filter
def inr(value):
    """Format a number in Indian numbering style, e.g. 850000 -> 8,50,000."""
    if value is None or value == "":
        return "0"
    try:
        num = int(round(Decimal(str(value))))
    except (InvalidOperation, ValueError, TypeError):
        return str(value)
    sign = "-" if num < 0 else ""
    digits = str(abs(num))
    if len(digits) <= 3:
        return f"{sign}{digits}"
    last3 = digits[-3:]
    rest = digits[:-3]
    groups = []
    while len(rest) > 2:
        groups.append(rest[-2:])
        rest = rest[:-2]
    if rest:
        groups.append(rest)
    return f"{sign}{','.join(reversed(groups))},{last3}"


@register.filter
def category_icon(slug):
    return CATEGORY_ICONS.get(slug, "bi-gear-wide-connected")


@register.filter
def category_image(slug):
    return CATEGORY_IMAGES.get(slug, "images/cat_cnc.svg")


@register.filter
def condition_badge(condition):
    return CONDITION_BADGES.get(condition, "umi-badge-good")
