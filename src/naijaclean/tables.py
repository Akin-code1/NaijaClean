import math
from collections.abc import Iterable, Mapping
from functools import lru_cache
from typing import Any

import pandas as pd

from .currency import clean_currency
from .dates import clean_date
from .geography import validate_location
from .missing import DEFAULT, missing_mask
from .names import clean_name
from .phone import clean_phone
from .report import Report


def _analyse(
    df: pd.DataFrame,
    columns: Mapping[str, str] | None,
    placeholders: Iterable[str],
    order: str,
    *,
    materialize: bool = True,
) -> tuple[pd.DataFrame, dict, dict, dict]:
    if not df.columns.is_unique or not all(isinstance(c, str) for c in df):
        raise ValueError("use unique string headers")
    if order not in ("reject", "dmy", "mdy"):
        raise ValueError("unknown date order")
    roles = ["phone", "currency", "amount", "name", "date", "state", "lga"]
    schema = {k: k for k in roles if k in df} if columns is None else dict(columns)
    if any(k not in roles or v not in df for k, v in schema.items()) or len(
        set(schema.values())
    ) != len(schema):
        raise ValueError("invalid column mapping")
    if ("state" in schema) != ("lga" in schema) and columns is not None:
        raise ValueError("map both state and lga for location validation")
    mask = missing_mask(df, placeholders)
    invalid: dict[str, int] = {}
    checked: dict[str, int] = {}
    changed: dict[str, int] = {}
    out = pd.DataFrame(index=df.index)
    funcs: dict[str, Any] = {
        "phone": clean_phone,
        "currency": clean_currency,
        "amount": clean_currency,
        "name": clean_name,
        "date": lambda x: clean_date(x, order=order),
    }

    def add(label: str, fields: list[str], fn: Any) -> None:
        invalid[label] = checked[label] = changed[label] = 0
        results = []
        flags = []
        cached = lru_cache(4096, typed=True)(fn)
        for row, skip in zip(
            df[fields].itertuples(index=False, name=None), mask[fields].any(axis=1)
        ):
            values = (None,) * len(fields)
            status = "missing"
            if not skip:
                checked[label] += 1
                try:
                    val = cached(*row)
                    if len(fields) == 2:
                        status = val.status
                        values = (val.state, val.lga)
                    else:
                        status = "valid" if val is not None else "invalid"
                        values = (val,)
                except ValueError:
                    status = "ambiguous"
                if status != "valid":
                    invalid[label] += 1
                elif tuple(map(str, row)) != tuple(map(str, values)):
                    changed[label] += 1
            if materialize:
                results.append(values)
                flags.append(status)
        if not materialize:
            return
        for i, c in enumerate(fields):
            out[c + "_clean"] = pd.Series(
                [r[i] for r in results], index=df.index, dtype=object
            )
        out[label + "_status"] = flags

    for role, c in schema.items():
        if role in funcs:
            add(role, [c], funcs[role])
    if {"state", "lga"} <= schema.keys():
        add("location", [schema["state"], schema["lga"]], validate_location)
    return out, invalid, checked, {"mask": mask, "changed": changed}


def clean(
    df: pd.DataFrame,
    *,
    columns: Mapping[str, str] | None = None,
    placeholders: Iterable[str] = DEFAULT,
    order: str = "reject",
) -> pd.DataFrame:
    out = _analyse(df, columns, placeholders, order)[0]
    if not out.columns.size:
        raise ValueError("no recognised fields to clean")
    return pd.concat([df.copy(), out], axis=1, verify_integrity=True)


def audit(
    df: pd.DataFrame,
    *,
    columns: Mapping[str, str] | None = None,
    placeholders: Iterable[str] = DEFAULT,
    order: str = "reject",
    weights: Mapping[str, float] | None = None,
    threshold: float = 0.5,
) -> Report:
    if not 0 <= threshold <= 1:
        raise ValueError("threshold must be a fraction")
    _, invalid, checked, extra = _analyse(
        df, columns, placeholders, order, materialize=False
    )
    mask, changed = extra["mask"], extra["changed"]
    n, m = df.shape
    repeats = int(df.duplicated().sum()) if m else 0
    missing = {k: int(v) for k, v in mask.sum().items()}
    pct = {k: 100 * v / max(n, 1) for k, v in missing.items()}
    errors = sum(invalid.values())
    counts = {
        "missing": (sum(missing.values()), n * m),
        "duplicates": (repeats, n if m else 0),
        "invalid": (errors, sum(checked.values())),
        "formatting": (sum(changed.values()), sum(checked.values()) - errors),
    }
    w = {k: 1.0 for k in counts}
    if weights:
        w.update(weights)
    if (
        w.keys() != counts.keys()
        or any(not math.isfinite(v) or v < 0 for v in w.values())
        or not 0 < sum(w.values()) < math.inf
    ):
        raise ValueError("use finite nonnegative weights with positive total")
    total = sum(w[k] for k, (_, d) in counts.items() if d)
    score = (
        round(
            100
            * (1 - sum(w[k] / total * (a / d) for k, (a, d) in counts.items() if d)),
            2,
        )
        if total
        else None
    )
    actions = {
        "missing": "Review source records for missing fields.",
        "duplicates": "Compare repeat rows before merging.",
        "invalid": "Review rejected or ambiguous values against source records.",
        "formatting": "Review normalized columns before adoption.",
    }
    return Report(
        rows=n,
        columns=m,
        dtypes={k: str(t) for k, t in df.dtypes.items()},
        missing=missing,
        missing_pct=pct,
        excessive=[k for k, p in pct.items() if p > 100 * threshold],
        duplicates=repeats,
        invalid=invalid,
        checked=checked,
        formatting=changed,
        weights=w,
        failures_and_opportunities=counts,
        score=score,
        recommendations=[actions[k] for k, (a, d) in counts.items() if a],
    )


@pd.api.extensions.register_dataframe_accessor("naija")
class Accessor:
    def __init__(self, obj: pd.DataFrame):
        self.obj = obj

    def clean_phone(self, column: str) -> pd.Series:
        return clean_phone(self.obj[column])

    def validate_location(self, state: str, lga: str, **kwargs: Any) -> pd.Series:
        return pd.Series(
            [
                validate_location(a, b, **kwargs)
                for a, b in zip(self.obj[state], self.obj[lga])
            ],
            index=self.obj.index,
            dtype=object,
        )

    def audit(self, **kwargs: Any) -> Report:
        return audit(self.obj, **kwargs)

    def clean(self, **kwargs: Any) -> pd.DataFrame:
        return clean(self.obj, **kwargs)
