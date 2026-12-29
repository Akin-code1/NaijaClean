import re
from decimal import Decimal

_AMOUNT = re.compile(
    r"([+-]?)\s*(?:NGN|₦|N)?\s*([+-]?)\s*((?:[0-9]{1,3}(?:,[0-9]{3})+|[0-9]+)(?:\.[0-9]{1,2})?)",
    re.IGNORECASE,
)


def clean_currency(value: object) -> Decimal | None:
    if isinstance(value, Decimal):
        return (
            value
            if value.is_finite() and value.as_tuple().exponent in (-1, -2, 0)
            else None
        )
    s = str(value).strip()
    if len(s) > 256:
        return None
    accounting = s.startswith("(") and s.endswith(")")
    match = _AMOUNT.fullmatch(s[1:-1].strip() if accounting else s)
    if not match:
        return None
    a, b, digits = match.groups()
    if (a and b) or (accounting and (a or b)):
        return None
    return Decimal(
        ("-" if accounting or "-" in (a, b) else "") + digits.replace(",", "")
    )
