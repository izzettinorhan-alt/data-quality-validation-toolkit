# Data Quality Validation Toolkit

**Orhan Engineering Labs (OEL) · v0.12.0-rc.1**

Educational software companion to *Data Quality Engineering* by İzzettin Orhan (BOOK76).

**Premium Knowledge. Accessible Prices.**

This toolkit teaches measurable quality obligations, data contracts and schema compatibility, key and monetary reconciliation, freshness, statistical screening, monitoring, evidence gates, incident reachability and local SQLite promotion. The capstone uses synthetic data and retains per-attempt evidence.

## Quick start

Tested with Python 3.12 on Linux. Extract the release archive (or clone the repository after publication) and open its root directory. The core requires no external dependencies or install step.

```sh
python3 -B -m unittest -v
python3 -B platform_lab.py
python3 -B check_ch08_ch10.py
python3 -B capstone.py capstone-run
```

On Windows use `py -3.12 -B` in place of `python3 -B`. Windows and macOS execution have not been verified. Use a fresh output directory for every capstone run.

## Optional integration labs

Use separate disposable Python environments. Great Expectations Core 1.3.8 and dbt Core 1.9.8 / dbt-duckdb 1.9.6 are pinned in the respective tested dependency lists. Never connect production databases or use real customer data.

### Great Expectations

```sh
python3 -m venv .venv-gx
.venv-gx/bin/python -m pip install -r requirements-gx-tested.txt
.venv-gx/bin/python -B gx_lab.py
.venv-gx/bin/python -B gx_checkpoint_lab.py
```

Three null-check scenarios and two checkpoint scenarios illustrate expected successes and failures.

### dbt and DuckDB

```sh
python3 -m venv .venv-dbt
.venv-dbt/bin/python -m pip install -r requirements-dbt-tested.txt
cd dbt_quality
../.venv-dbt/bin/python fixture.py clean
../.venv-dbt/bin/dbt build --profiles-dir .
../.venv-dbt/bin/dbt source freshness --profiles-dir .
../.venv-dbt/bin/python fixture.py bad
../.venv-dbt/bin/dbt build --profiles-dir .
../.venv-dbt/bin/python fixture.py stale
../.venv-dbt/bin/dbt source freshness --profiles-dir .
```

Bad and stale cases intentionally produce nonzero exit status. `fixture.py` replaces the disposable local database table; run only in the copied laboratory directory. For Windows use the equivalent virtual environment Scripts executables.

## License and scope

Original toolkit source, tests, synthetic fixtures and accompanying documentation are MIT-licensed. See [LICENSE](LICENSE) and [NOTICE](NOTICE). The textbook, manuscript, cover and EPUB are excluded. Third-party dependencies are not bundled and retain their respective licenses. No affiliation with Great Expectations, dbt Labs or DuckDB is asserted.

See [TECHNICAL_GUIDE.md](TECHNICAL_GUIDE.md), [RELEASE_NOTES.md](RELEASE_NOTES.md) and the historical [CHANGE_HISTORY.md](CHANGE_HISTORY.md).

## Limitations

Educational pre-release, not production software: no distributed or authenticated production quality platform, privacy certification, production deployment, scalable storage or integrated transactional evidence store. SHA-256 identifies content but does not prove authenticity. Local synthetic validation is not evidence of production reliability.
