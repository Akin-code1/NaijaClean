import unicodedata
from collections.abc import Iterable


def clean_name(value: object, *, titles: Iterable[str] = ()) -> str | None:
    if not isinstance(value, str):
        return None
    words = unicodedata.normalize("NFC", value).split()
    remove = {s.casefold().rstrip(".") for s in titles}
    i = 0
    while i < len(words) and words[i].casefold().rstrip(".") in remove:
        i += 1
    return " ".join(words[i:]) or None
