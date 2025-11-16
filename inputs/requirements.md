Title: CLI that summarizes CSV columns and computes basic stats

As a user, I provide a path to a CSV file. The tool should:
- Print per-column type inference (numeric/string/boolean/date).
- For numeric columns: count, mean, std, min, max, 5-number summary.
- For non-numeric: top 10 frequent values with counts.
- Provide a `--json` flag to emit the same info as JSON.
- Include unit tests.

Deliverables:
- CLI entry point `csvstats` (python) or `python -m csvstats`.
- Small README with usage.
