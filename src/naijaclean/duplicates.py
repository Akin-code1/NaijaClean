from difflib import SequenceMatcher
from itertools import combinations

import pandas as pd

from .geography import key
from .missing import missing_mask


def duplicates(
    df: pd.DataFrame,
    columns: list[str] | None = None,
    *,
    cutoff: float | None = None,
    max_pairs: int = 100000,
) -> pd.DataFrame:
    """Return positional pairs. Exact repeats reference the first occurrence."""
    part = df if columns is None else df[columns]
    if not len(part.columns):
        raise ValueError("select matching columns")
    records = []
    if cutoff is None:
        first: dict[int, int] = {}
        groups = part.groupby(
            list(part.columns), dropna=False, sort=False, observed=True
        ).ngroup()
        for i, g in enumerate(groups):
            j = first.setdefault(g, i)
            if i != j:
                records.append((j, i, 1.0, "exact"))
    else:
        if not 0 <= cutoff <= 1:
            raise ValueError("invalid cutoff")
        if len(df) * (len(df) - 1) // 2 > max_pairs:
            raise ValueError("split data into smaller blocks before fuzzy matching")
        rows = [tuple(map(key, row)) for row in part.itertuples(index=False, name=None)]
        if any(len(field) > 512 for row in rows for field in row):
            raise ValueError("fuzzy fields must be at most 512 characters")
        missing = missing_mask(part).any(axis=1).tolist()
        for i, j in combinations(range(len(rows)), 2):
            if missing[i] or missing[j]:
                continue
            scores = [
                SequenceMatcher(None, a, b, autojunk=False).ratio()
                for a, b in zip(rows[i], rows[j])
            ]
            if min(scores) >= cutoff:
                records.append((i, j, min(scores), "minimum similarity"))
    return pd.DataFrame(records, columns=["first", "repeat", "score", "reason"]).assign(
        fields=", ".join(map(str, part.columns))
    )
