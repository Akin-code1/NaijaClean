# NaijaClean

A customer gives a Lagos LGA with an Ogun address, a phone number with spaces and an amount with a currency symbol. NaijaClean flags the address for review and normalizes the other two fields offline.

Install from this checkout with Python 3.10 or newer.

```sh
python -m pip install ".[tables]"
```

```pycon
>>> from naijaclean import clean_phone, validate_location, clean_currency
>>> clean_phone("0803 456 7890")
'+2348034567890'
>>> validate_location(state="Ogun", lga="Ikeja").status
'mismatch'
>>> clean_currency("₦250,000.50")
Decimal('250000.50')

```

## Audit a registration file

```pycon
>>> import pandas as pd
>>> from naijaclean import audit
>>> df = pd.read_csv("examples/customers.csv", dtype=str, keep_default_na=False)
>>> report = audit(df)
>>> report["score"], report["duplicates"], report["invalid"]["location"]
(71.39, 1, 2)
>>> df.naija.clean_phone("phone").iloc[0]
'+2348034567890'
>>> df.naija.validate_location("state", "lga").iloc[1].status
'mismatch'
>>> df.naija.audit()["missing_pct"]["phone"]
25.0
>>> df.naija.clean()["date_status"].tolist()
['valid', 'ambiguous', 'ambiguous', 'valid']

```

```sh
naijaclean audit examples/customers.csv
naijaclean audit examples/customers.csv --format html --output report.html
naijaclean clean examples/customers.csv --output cleaned.csv
naijaclean validate examples/customers.csv
```

Validation intentionally exits 1 for this example. Cleaning appends values and review flags. Originals remain intact. A valid phone matches numbering metadata. Only a separate verification process can establish reachability.

See [installation and quick start](docs/index.md), [API and scoring](docs/api.md), [data sources](docs/sources.md), [benchmarks](docs/performance.md) and [five worked notebooks](examples/). Use `python -m pip install .` for scalar functions only.

Code © 2026 Akinwunmi Akinsulere, MIT. Geographic data adapted from [naija-data by Akanji Oluwaseun Gabriel](https://github.com/asgatcreation/naija-data), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See [NOTICE](NOTICE.md).
