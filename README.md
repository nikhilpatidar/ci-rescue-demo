# ci-rescue-demo

A deliberately broken CI pipeline, and the fix. Kept as a worked example of the
service I sell: a red build diagnosed, repaired, and proven green.

- **Broken run:** https://github.com/nikhilpatidar/ci-rescue-demo/actions/runs/46992444606
- **Fixed run:** https://github.com/nikhilpatidar/ci-rescue-demo/actions/runs/46992444632

Same tests. Same commit range. One red, one green.

## The failure

`broken.yml` pins Python **3.9**. When the ledger report was added, the code
started using `match`/`case`, which only parses on **3.10+**. Every run dies
with a `SyntaxError` in `app/ledger.py`, before a single test executes.

Locally it was green, because the developer's machine runs 3.12.

## The fix

`fixed.yml`:

- moves to `actions/setup-python@v5` with a **3.10 / 3.11 / 3.12 matrix**, so the
  floor the code needs is the floor CI enforces;
- caches pip keyed on both requirement files, so a dependency change busts the
  cache instead of restoring a stale one;
- keeps `fail-fast: false`, so one version failing does not hide the others.

Full write-up in [`docs/root-cause.md`](docs/root-cause.md).

## Run it

```bash
pip install -r requirements.txt -r requirements-dev.txt
pytest -q       # 8 passed
```

The app is a small ledger module (`app/ledger.py`) with tests for balances,
busiest day, running totals, refunds and entry classification.

## Why this repo exists

Buyers ask "have you actually done this?" This is the answer: a real failing
run, a root cause, and a diff that fixes it without deleting the failing test.
