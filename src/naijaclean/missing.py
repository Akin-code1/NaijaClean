from collections.abc import Iterable

import pandas as pd

DEFAULT = ("", "n/a", "null", "na")


def missing_mask(
    df: pd.DataFrame, placeholders: Iterable[str] = DEFAULT
) -> pd.DataFrame:
    tokens = {s.strip().casefold() for s in placeholders}
    return df.isna() | df.apply(
        lambda c: c.map(lambda x: isinstance(x, str) and x.strip().casefold() in tokens)
    ).astype(bool)


def completeness(
    df: pd.DataFrame, *, threshold: float = 0.5, placeholders: Iterable[str] = DEFAULT
) -> pd.DataFrame:
    if not 0 <= threshold <= 1:
        raise ValueError("threshold must be a fraction")
    counts = missing_mask(df, placeholders).sum()
    frac = counts / max(len(df), 1)
    return pd.DataFrame(
        {
            "missing": counts,
            "missing_pct": frac * 100,
            "complete": len(df) - counts,
            "excessive": frac > threshold,
        }
    )


def handle_missing(
    df: pd.DataFrame, *, action: str = "mark", placeholders: Iterable[str] = DEFAULT
) -> pd.DataFrame:
    mask = missing_mask(df, placeholders)
    if action == "drop":
        return df.loc[~mask.any(axis=1)].copy()
    if action != "mark":
        raise ValueError("use mark or drop")
    return df.mask(mask)
