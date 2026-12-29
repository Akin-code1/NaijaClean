#!/bin/sh
# Run from the source root with a Python 3.10+ interpreter and uv.
set -eu
unset PYTHONPATH
tmp=$(mktemp -d)
echo "Verification directory $tmp"
uv venv --python "$(command -v python)" "$tmp/env"
wheel="$PWD/dist/naijaclean-0.1.0-py3-none-any.whl"
cp -R README.md examples "$tmp/"
cd "$tmp"
. env/bin/activate
uv pip install "$wheel"
python -I - <<'PY'
from naijaclean import clean_phone, validate_location
from importlib.util import find_spec
assert find_spec("pandas") is None
assert clean_phone("0803 456 7890")=="+2348034567890"
assert validate_location("FCT","AMAC").valid
PY
uv pip install "$wheel[tables]"
python -I -m doctest README.md
naijaclean audit examples/customers.csv --format html --output report.html
naijaclean clean examples/customers.csv --output cleaned.csv
naijaclean validate examples/customers.csv > report.json && exit 1 || test "$?" = 1
python -I - <<'PY'
import json, naijaclean
from pathlib import Path
assert json.loads(Path("report.json").read_text())["score"] == 71.39
assert "phone_clean" in Path("cleaned.csv").read_text()
assert "Data quality audit" in Path("report.html").read_text()
print("Verified", naijaclean.__file__)
PY
