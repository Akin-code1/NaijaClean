import re
from typing import Any

import phonenumbers as pn


def clean_phone(value: Any) -> Any:
    """Return E.164 or None. Series retain index and name."""
    if hasattr(value, "map") and getattr(value, "ndim", 0) == 1:
        return value.map(clean_phone)
    s = str(value).strip()
    if (
        s.startswith(("-", "+-"))
        or s.endswith("-")
        or "--" in s
        or len(s) > 64
        or not re.fullmatch(r"\+?(?:[0-9\s-]|\([0-9]+\))+", s)
    ):
        return None
    s = re.sub(r"[\s()-]", "", s)
    if s.startswith("00234"):
        s = "+" + s[2:]
    elif s.startswith("234"):
        s = "+" + s
    try:
        n = pn.parse(s, "NG")
    except pn.NumberParseException:
        return None
    if pn.is_valid_number_for_region(n, "NG"):
        return pn.format_number(n, pn.PhoneNumberFormat.E164)
    return None
