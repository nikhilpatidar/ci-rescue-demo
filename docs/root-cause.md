# Root cause

## Symptom

Every push to `broken.yml` failed in under 30 seconds with:

```
  File "/home/runner/work/ci-rescue-demo/ci-rescue-demo/app/ledger.py", line 48
    match entry.kind:
    ^
SyntaxError: invalid syntax
```

No test ran. The job failed at import time.

## Why

`classify()` was added on 2026-01-12 and uses `match`/`case`, introduced in
Python 3.10. The workflow still pinned `python-version: "3.9"` from when the
repo was created.

Local runs were green because the development machine ran 3.12. The version
skew was invisible until CI ran it.

## Why the obvious fixes are wrong

- **Lowering the syntax** back to `if/elif` makes the suite pass but hides that
  the project needs 3.10+, and the next 3.10-only feature breaks it again.
- **Bumping the single pin to 3.12** without a matrix tests one version and
  retires the others silently.
- **Adding `continue-on-error`** turns a failing build green without fixing it.
  A red build that lies is worse than one that fails.

## Fix

Test the versions the project actually supports:

```yaml
strategy:
  fail-fast: false
  matrix:
    python-version: ["3.10", "3.11", "3.12"]
```

with `actions/setup-python@v5`, `cache: pip`, and
`cache-dependency-path` naming both requirement files.

## Prevention

- Keep the minimum supported version in one place: `python_requires` in
  packaging metadata, and the matrix derived from it.
- Add a lint job that runs on the floor version only, so a syntax break shows
  up in seconds rather than across the whole matrix.
- Treat `continue-on-error` as a bug to be removed, not a fix.
