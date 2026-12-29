import re
from datetime import date, datetime


def clean_date(value: object, *, order: str = "reject") -> date | None:
    """Raise ValueError for unresolved ambiguity. Invalid dates return None."""
    if order not in ("reject", "dmy", "mdy"):
        raise ValueError("order must be reject, dmy or mdy")
    if isinstance(value, datetime):
        return value.date() if isinstance(value.year, int) else None
    if isinstance(value, date):
        return value
    s = str(value).strip()
    if len(s) > 40:
        return None
    if re.fullmatch(r"[0-9]{1,2}([/.-])[0-9]{1,2}\1[0-9]{4}", s):
        a, b, y = map(int, re.split(r"[/.-]", s))
        candidates = {}
        for key, d, m in [("dmy", a, b), ("mdy", b, a)]:
            try:
                candidates[key] = date(y, m, d)
            except ValueError:
                continue
        if len(set(candidates.values())) > 1:
            if order == "reject":
                raise ValueError("ambiguous date")
            return candidates[order]
        return next(iter(candidates.values()), None)
    for fmt in ("%Y-%m-%d", "%Y/%m/%d", "%d %B %Y", "%d %b %Y", "%d-%b-%Y"):
        try:
            return datetime.strptime(s, fmt).date()
        except ValueError:
            continue
    return None
