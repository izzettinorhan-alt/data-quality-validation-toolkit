# v0.12.0-rc.1 — 20 December 2026

First MIT-licensed educational release candidate, based on the preserved v0.12 candidate source. Author approved the MIT license and public software distribution on 20 December 2026.

- Includes the full original standard-library toolkit, ten test modules, capstone, and optional GX/dbt laboratories.
- Source code, test code, dependency pins and dbt fixtures unchanged from the locked companion checkpoint.
- Added active MIT license, notice, installation instructions, release notes and ignore rules.
- Production deployment, live customer data, platform scalability and Windows/macOS operation are unverified. Intended as a GitHub pre-release, not a production-ready release.

## Local validation

Linux / Python 3.12.16: 195/195 core unit tests passed, plus the platform and reconciliation scripts. The capstone produced eight HOLD outcomes, one RELEASE and one CONFLICT. GX Core 1.3.8: five expected outcomes passed; optional telemetry transmission was unavailable (HTTP 503), not required for the labs. dbt: clean build and freshness succeeded; bad build and stale freshness failed as expected. These are local fixtures only.
