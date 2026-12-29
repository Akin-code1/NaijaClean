"""Run with the naija-data 1.0.0 wheel as argument."""

import hashlib
import json
import sys
import zipfile
from pathlib import Path

wheel = Path(sys.argv[1])
assert (
    hashlib.sha256(wheel.read_bytes()).hexdigest()
    == "b6598bab090620d905bc2e1ca24c2268ae27ae8a90b0b9dd9a835e9346e1bb34"
)
z = zipfile.ZipFile(wheel)


def rows(name: str) -> list[dict]:
    return json.loads(z.read(f"naija_data/_data/{name}.json"))


states = {r["code"]: [r["name"], r["aliases"], []] for r in rows("states")}
for r in rows("lgas"):
    areas = states[r["state_code"]][2]
    names = {
        a["name"].replace("-", " ")
        for a in rows("lgas")
        if a["state_code"] == r["state_code"]
    }
    areas.append(
        [r["name"], [a for a in r["aliases"] if a.replace("-", " ") not in names]]
    )
assert len(states) == 37 and sum(len(s[2]) for s in states.values()) == 774
Path("src/naijaclean/areas.json").write_text(
    json.dumps(list(states.values()), ensure_ascii=False, indent=1) + "\n",
    encoding="utf8",
)
