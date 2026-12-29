# Design and review

Scalar modules implement independent policies for phones, dates, names, money and geography. Importing the package builds the geography index from local JSON. Pandas availability triggers registration of the naija accessor. The table layer delegates each recognized role to a scalar operation and caches at most 4,096 distinct values per role during one pass. Only cleaning materializes derived columns. The report layer serializes summaries without reading files. The CLI owns CSV parsing and output creation.

## Release review

| Perspective | Risk examined | Decision |
| --- | --- | --- |
| Maintainer | Drift between scalar, CLI and table behavior | Reuse the same validators and run README examples |
| Nigerian data engineering | Administrative aliases colliding with other LGAs | Filter canonical conflicts at extraction and test all 774 mappings |
| Statistical | Counting an absent phone as both missing and invalid | Skip incomplete checks and publish denominators |
| Packaging | Accidental dependence on a source checkout | Ship package data and test the built wheel elsewhere |
| Contributor | Unclear data regeneration | Pin upstream artifact and provide an extraction command |
| Security | CSV injection, error disclosure and accidental overwrites | Escape HTML, keep reports aggregate, suppress raw CSV errors and require fresh CLI paths |

Fuzzy detection is intentionally bounded. CSV input and results must fit memory. When processing partitions, track cross-partition repeats separately and combine counts before scoring. Averaging partition scores can distort the result.
