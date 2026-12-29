# Contributing

Use a fresh virtual environment from the project root.

```sh
python -m pip install -e ".[dev]"
ruff format --check .
ruff check .
mypy src
pytest
python -m doctest README.md
mkdocs build --strict
python tools/notebooks.py
```

Start with a small failing fixture under tests. Explain the source convention and keep the original available. Include representative failures and an idempotence check where applicable. Use synthetic examples only. For data changes include provenance, redistribution rights and the diff produced by tools/extract.py. See [sources](docs/sources.md). Keep notebooks free of execution output. Submit a focused pull request describing compatibility and verification.
