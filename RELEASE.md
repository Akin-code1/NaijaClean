# Release checklist

1. Confirm ownership of the intended Akin-code1 GitHub namespace, PyPI name availability, licenses and the data update diff. Enable private vulnerability reports once the project exists.
2. Review version and changelog. Run every check in CONTRIBUTING.md on a clean checkout. Inspect coverage and execute examples. Rerun benchmarks if behavior changes.
3. Build in a fresh output directory with `python -m build`. Run `python -m twine check --strict dist/*`. Inspect archives for licenses, areas.json, py.typed and accidental private files. Record SHA-256 digests.
4. Install the wheel in a fresh environment outside the repository, first alone and then with tables. Verify phone, currency, geography, the accessor and CLI.
5. After explicit publication approval, create the public NaijaClean repository under Akin-code1, review the staged tree, commit with the true author and date, push main and tag v0.1.0. Require CI success. Publish the reviewed files using a trusted publisher or `python -m twine upload dist/*` with a project-scoped token where available. Do not place tokens in the repository. Verify installation from the index and attach checksums to the GitHub release.

## Next milestones

- Compare aliases and codes against a second versioned Nigerian source and publish a geographic change log.
- Add streaming CSV summaries with cross-chunk repeat tracking.
- Calibrate duplicate suggestions on labelled synthetic pairs and expose per-field similarity evidence.
