# Technical guide
## Inputs, evidence, and decisions
The core works on limited in-memory synthetic inputs defined in the book. See the CHANGE_HISTORY.md for module history. All rule outcomes carry their stated scope; UNKNOWN and ERROR cannot substitute for PASS. The contracts gate requires exactly one matching report for each required rule/version and snapshot identity.

The capstone fixes four obligations: global key uniqueness, partition-aware order reconciliation, timestamp freshness within 3,600 seconds, and expected partition identity. A separate four-order reference has two partitions. Each candidate's digest includes UTC time, partition names, and sorted rows. The candidate and independently supplied reference are not taken from a real system. A JSON composite label represents partition and order key during comparison. The fixture treats cents as integers in a fixed currency.

The following scenarios are expected in the bundled drill:
- Missing, duplicate, swapped, stale, misplaced, missing-evidence, wrong-snapshot, and old-version: HOLD.
- Corrected: RELEASE.
- Stale writer: CONFLICT.

Each per-attempt JSON contains the actual supplied evidence, verdict, reason and pointer. The current SQLite registry is the only local publication pointer. The incident JSON contains hypothetical dependencies and explicitly unresolved consumer impact. No network or external publication is invoked. The CLI refuses to reuse an existing output directory. Outputs are reproducible in meaning using the same fixed data and implementation; SQLite byte layouts are not a cross-platform reproducibility promise.

## Tests
The unittest suite covers bounded positive and negative fixtures. A successful regression test can verify an expected validation failure. Read the actual assertion before changing it. Optional GX/dbt scripts require their tested environment specifications. The README includes commands; the book explains their expected output.

## Release boundary
Author approval, license approval, secure distribution process, and final book approval are separate gates. Do not infer production readiness from local regression outcomes.
