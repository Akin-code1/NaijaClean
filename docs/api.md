# API and scoring

Import the following names from `naijaclean`. Keep input as text where leading zeros or decimal precision matter.

## Scalar operations

- `clean_phone(value)` returns an E.164 string or `None`. Local trunk, bare national, 234, +234 and 00234 forms are supported with spaces, parentheses and hyphens. Input is limited to 64 characters. A Pandas Series maps elementwise with its index and name intact. No subscriber lookup or carrier inference occurs.
- `clean_currency(value)` returns `Decimal` or `None`. Use plain amounts or a leading NGN, N or ₦, optional comma grouping in threes, a decimal point and up to two fractional digits. A sign may precede or follow the prefix. Parentheses indicate a negative and cannot combine with a sign. No rounding. Text limit 256 characters. Supply fixed-point Decimal values with scale 0–2.
- `clean_name(value, titles=())` normalizes NFC and whitespace, preserving case, order, apostrophes and hyphens. Use `titles=["Dr", "Chief"]` to remove matching leading tokens with optional final periods. Non-text or empty results return `None`.
- `clean_date(value, order="reject")` returns a date or `None` for invalid input. Date and datetime objects are accepted. Time is discarded without zone conversion. Accepts year-first hyphen or slash, four-digit-year-last numeric dates with dot, slash or hyphen, and day plus local month name plus year. Ambiguous dates raise ValueError unless order is `dmy` or `mdy`. The order resolves ties only. Impossible dates never roll forward.
- `validate_location(state, lga, cutoff=None)` returns a frozen Location with original_state, original_lga, valid, status, state, lga and suggestions. Canonical fields populate only on valid pairs. Other statuses are mismatch, ambiguous, unknown_state and unknown_lga. A known LGA in another jurisdiction suggests the actual pair. A cutoff from 0 to 1 enables up to three close spellings via difflib. Scores measure character similarity, never probability. Review suggestions manually.

## Tables

Install the tables extra. Pass a flat DataFrame of hashable scalar cells with unique string headers. Function calls leave the input intact.

- `clean(df, columns=None, placeholders=..., order="reject")` returns a copy with `<column>_clean` and `<role>_status`. Locations share `location_status`. Missing, invalid and ambiguous values leave empty cleaned cells. Generated header collisions raise ValueError. Apply again to the raw columns only.
- `audit(df, columns=None, placeholders=..., order="reject", weights=None, threshold=0.5)` returns a dict-like Report. Both functions infer exact lowercase phone, amount, currency, name, date and the pair state/lga. An explicit role-to-header mapping replaces inference, for example `columns={"phone":"mobile","amount":"fee"}`. Include both location fields. Incomplete pairs count toward missingness and skip validation.
- `df.naija.clean()` and `df.naija.audit()` forward keyword arguments. `df.naija.clean_phone("mobile")` and `df.naija.validate_location("region","district",cutoff=0.8)` return Series.
- `missing_mask(df, placeholders=...)` marks native nulls and stripped, case-insensitive blanks, NA, N/A and NULL. Passing a collection replaces those tokens. `completeness(df, threshold=0.5, placeholders=...)` returns counts, missing_pct and excessive flags for fractions strictly above threshold. Empty columns have zero observed missing percentage. `handle_missing(df, action="mark", placeholders=...)` marks nulls or explicitly drops incomplete rows with `action="drop"`. No imputation occurs.
- `duplicates(df, columns=None, cutoff=None, max_pairs=100000)` returns zero-based first/repeat positions, fields, reason and score. Exact grouping includes nulls. Each repeat references the first row. With cutoff 0–1, every field must meet that minimum SequenceMatcher ratio after case, spacing and hyphen normalization. Incomplete pairs are skipped. Fuzzy mode compares all pairs, limits fields to 512 characters and rejects oversized pair sets. Block large files by a trusted key first. No automatic removal.

## Reading a score

The audit reports failures and opportunities for four components.

| Component | Failures | Opportunities |
| --- | --- | --- |
| missing | missing cells | all cells |
| duplicates | full raw row repeats after first | rows with a schema |
| invalid | failed or ambiguous validations | nonmissing checked values or location pairs |
| formatting | valid values whose string representation changes | valid checks |

Weights default to one per component. Override selected weights with `weights={"invalid":3,"formatting":0}`. Use finite nonnegative numbers with positive total. Exclude components with zero opportunities. Divide each failure count by its opportunities, average these fractions using remaining weights and subtract the result from one. Multiply by 100 and round to two decimals. Return null when no positive weight applies. Compare like schemas, data versions and policies only. The score does not estimate correctness of source records.

`report.export("json")` returns text. `report.export("html", "audit.html")` also writes a path, replacing existing content. CSV has metric and json_value columns for lossless nested summaries. Reports contain headers and aggregates. Protect sensitive headers.
