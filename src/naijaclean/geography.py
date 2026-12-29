import json
from dataclasses import dataclass
from difflib import get_close_matches
from importlib.resources import files


def key(s: object) -> str:
    return (
        " ".join(str(s).casefold().replace("-", " ").split()) if s is not None else ""
    )


_states: dict[str, str] = {}
_index: dict[str, set[tuple[str, str]]] = {}
for state, aliases, areas in json.loads(
    files(__package__).joinpath("areas.json").read_text("utf8")
):
    for alias in [state, *aliases]:
        _states[key(alias)] = state
    for area, variants in areas:
        for alias in [area, *variants]:
            _index.setdefault(key(alias), set()).add((state, area))


@dataclass(frozen=True)
class Location:
    original_state: object
    original_lga: object
    status: str
    state: str | None = None
    lga: str | None = None
    suggestions: tuple[str, ...] = ()

    @property
    def valid(self) -> bool:
        return self.status == "valid"


def validate_location(
    state: object, lga: object, *, cutoff: float | None = None
) -> Location:
    if cutoff is not None and not 0 <= cutoff <= 1:
        raise ValueError("cutoff must be between zero and one")
    s = _states.get(key(state))
    pairs = _index.get(key(lga), set())
    hits = [p for p in pairs if p[0] == s]
    if len(hits) == 1:
        return Location(state, lga, "valid", *hits[0])
    if len(hits) > 1 or (not s and len(pairs) > 1):
        status = "ambiguous"
    elif not s:
        status = "unknown_state"
    elif pairs:
        status = "mismatch"
    else:
        status = "unknown_lga"
    choices = {f"{a} / {b}" for a, b in pairs}
    if cutoff is not None:
        if not s:
            choices.update(
                _states[k]
                for k in get_close_matches(key(state)[:100], _states, cutoff=cutoff)
            )
        elif not pairs:
            options = {k for k, v in _index.items() if any(a == s for a, b in v)}
            choices.update(
                b
                for k in get_close_matches(
                    key(lga)[:100], sorted(options), cutoff=cutoff
                )
                for a, b in _index[k]
                if a == s
            )
    return Location(state, lga, status, suggestions=tuple(sorted(choices)))
