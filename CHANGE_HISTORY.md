> Historical development record. Earlier proposed-license statements describe prior checkpoints only; the current release is MIT-licensed (see LICENSE).

# Orhan Engineering Labs — Data Quality Validation Toolkit v0.01
Prototype for BOOK76. Python 3.12, standard library only. No installation needed: from this directory run `python3 quality.py` and `python3 -m unittest -v`. Synthetic data only. Exact thresholds use fractions; missing evidence fails closed for this teaching policy. Not a production validator: no schema typing, external reference reconciliation, streaming or adapters yet. Proposed MIT license pending author approval; not published.

## v0.02 additions
`measurement.py` implements distinct-ID set coverage, approximate Wilson proportion intervals, numeric profiling (missing/invalid/valid counts, median and MAD), and exact event-budget accounting. Run all 27 tests with `python3 -B -m unittest -v`. Use on small synthetic fixtures; no vendor integrations yet.

## v0.03 additions
`contracts.py`: evidence identity gate, flat schema validation, directional structural compatibility. Run `python3 -B -m unittest -v` for all 50 regression tests. No claim of full schema engine, cryptographic identity validation, or production promotion enforcement.

## v0.04 additions
`integrity.py`: key and reference counts, conditional domain rules, one-to-one monetary reconciliation and per-currency delta. Run `python3 -B check_ch08_ch10.py` and `python3 -B -m unittest -v`. Real SQLite constraint behavior tested; teaching implementation is bounded to small in-memory fixtures, not a distributed validator.

## v0.05 additions
`executable.py`: SQLite assertions and isolated Python rule runner; run `python3 -B -m unittest -v` for 90 tests. Optional `gx_lab.py` requires a separate environment with packages pinned in `requirements-gx-tested.txt`; tested GX Core 1.3.8, pandas 2.1.4, NumPy 1.26.4. Three real cases executed. GX suite, checkpoints and dbt not yet integrated. Do not use globally conflicting dependencies.

## v0.06 additions
`gx_checkpoint_lab.py`: real GX 1.3.8 two-scenario checkpoint/action experiment, no external notifications. Use requirements-gx-tested.txt. `dbt_quality/`: local synthetic dbt DuckDB project, tested using requirements-dbt-tested.txt in a separate virtual environment. From dbt_quality run python fixture.py clean, dbt build --profiles-dir ., dbt source freshness --profiles-dir .; repeat with bad and stale cases as instructed. Disposable database only; do not reuse a production target. Actual JSON/log evidence in Recovery. 90 standard tests plus separate integration scenarios.

## v0.07 additions
`monitoring.py`: timezone-aware arrival classification, categorical total variation distance, relative volume change, robust count screening with zero-MAD fallback and insufficient-history status. Run `python3 -B -m unittest -v` for 112 standard tests. Small deterministic fixtures only; monitoring signals are not release approvals.

## v0.08 additions
`operations.py`: seasonal grouping, adjudicated alert precision/recall/coverage, deterministic evidence digest, and SQLite conditional promotion. Run `python3 -B -m unittest -v` in toolkit for 132 regression tests. Registry assumes trusted evidence, policy and immutable snapshot identities; no distributed transaction, authenticated evidence or actual data storage. Proposed license still pending approval.

## v0.09 additions
`incident.py`: version-aware graph reachability, one-row-per-ID fixed-currency recovery reconciliation, dated rule selection with overlap rejection. Run `python3 -B -m unittest -v` from toolkit for 155 regression tests. No production lineage collection, business-action reversal, authorization, or comprehensive policy scheduler; these are bounded teaching models.

## v0.10 additions — complete chapter draft checkpoint
`platform_lab.py`: exact compatible partition aggregation, bounded diagnostic summary, immutable synthetic snapshot, and local evidence-to-promotion demonstration. Run `python3 -B -m unittest -v` and `python3 -B platform_lab.py` for 182 tests and the five-line drill. This is not anonymization, a scalable engine, a production snapshot store or an authenticated quality service. See the capstone for student deliverables beyond the implemented local example.
