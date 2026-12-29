# Install and run NaijaClean

From an unpacked source distribution or checkout, create a Python 3.10+ environment.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install ".[tables]"
naijaclean audit examples/customers.csv
```

On Windows PowerShell activate with `.venv\Scripts\Activate.ps1`. Install `.` instead for scalar functions and geography only. A wheel can be installed with `python -m pip install "dist/naijaclean-0.1.0-py3-none-any.whl[tables]"`. For offline deployment, download wheels with dependencies on a connected matching platform and install from that directory with `--no-index --find-links`.

## Review a mismatch

```python
import pandas as pd
import naijaclean as nc

df = pd.read_csv("examples/survey.csv", dtype=str, keep_default_na=False)
review = df.naija.validate_location("state", "lga", cutoff=0.7)
print(review.iloc[1].suggestions)
cleaned = nc.clean(df)
print(cleaned.loc[cleaned.location_status != "valid", ["response", "location_status"]])
```

The second response suggests Ikeja. Check the original questionnaire before adopting it. See [API](api.md) for thresholds and [sources](sources.md) for coverage.

## Command line

```sh
naijaclean audit examples/customers.csv --format html --output report.html
naijaclean validate examples/customers.csv
naijaclean clean examples/insurance.csv --order dmy --output reviewed.csv
```

Use a fresh output filename. Input must be UTF-8 CSV with optional BOM, unique nonempty headers and consistent row lengths. The parser rejects NULs and uses Python's CSV field size limit. The CLI keeps values as strings, including leading zeros. Clean always emits CSV and requires an output path. Audit and validate print JSON by default or accept `--format csv` or `--format html`. All commands accept `--order reject|dmy|mdy`.

Exit 0 means success. Validate returns 1 for any invalid or ambiguous checked field. Missing values and repeated rows are separate report findings. Exit 2 signals invalid usage, I/O errors or unusable input. Audit accepts unrecognized columns for general profiling. Clean and validate require at least one recognized field.

The five numbered notebooks in `examples` run in order or independently. Use a kernel with the tables extra. All examples are constructed fixtures. Never dial sample numbers.
