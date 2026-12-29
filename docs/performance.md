# Performance

One local run per size on macOS 27.2.1 arm64 with CPython 3.12.16, Pandas 3.1.2 and phonenumberslite 9.0.46. Each fresh process audits then cleans six synthetic columns. Timings exclude imports and input generation. Peak resident memory includes the interpreter, data, both operations and result.

| Rows | Audit seconds | Clean seconds | Peak MiB |
| ---: | ---: | ---: | ---: |
| 1,000 | 0.0089 | 0.0080 | 71.7 |
| 10,000 | 0.0594 | 0.0618 | 75.8 |
| 100,000 | 0.5691 | 0.5767 | 115.8 |

Reproduce on macOS or Linux after installation.

```sh
for n in 1000 10000 100000
do
  python tools/bench.py "$n"
done
```

IDs and amounts vary. Phones alternate between two inputs. Location and date repeat. Per-call caches benefit repeated inputs. These single observations exclude fuzzy matching and file I/O. They cannot predict performance on unrelated datasets.
