# Issues and Fixes

| Issue | Cause | Fix | Status |
|---|---|---|---|
| Port 5432 occupied | Existing user PostgreSQL service | SmartCRM uses host port 55432 | VALIDATED |
| Official MinIO image unavailable | Registry withdrawal in 2026 | Pinned compatible open-source rebuild and documented risk | TESTED |
| Spark image pulled before build | Worker had image but no build definition | Added shared build definition | VALIDATED |
| PySpark version drift | `delta-spark` dependency resolution | Installed Delta Python package with `--no-deps` | VALIDATED |
| Ivy path denied | Container user home is `/nonexistent` | Configured `/tmp/.ivy2` | VALIDATED |
| Pytest temp access denied | Host temporary directory permissions | Repository-local `.pytest-tmp` | VALIDATED |
| Git dubious ownership | Sandbox and host identities differ | Use command-scoped `safe.directory`; do not modify global config | TESTED |
| Olist authentication absent | Kaggle download requires credentials | Manual ZIP import plus synthetic compatible fallback | IMPLEMENTED |
| Spark packages lost after recreate | Ivy cache lived inside ephemeral container | Added persistent `spark-ivy-cache` volume shared by Spark services | IMPLEMENTED |
| Silver orders collapsed by customer | Generic CDC key precedence selected `customer_id` for order records | Entity-specific primary/composite keys; rebuild required | CORRECTED |
| Spark ML import failed | Base Spark Python image did not include NumPy | Pin `numpy==1.26.4` in the reproducible Spark image | CORRECTED |
| PyPI TLS interception / socket denial | Build received an untrusted self-signed chain; later host connection failed with `WinError 10013`; no project proxy configured | Pinned official CPython 3.11 manylinux wheel, size and SHA-256; verified-TLS downloader; offline `--no-index` install; awaiting network access | BLOCKED_EXTERNAL |
| Docker/WSL access unavailable | Restricted process initially could not access the Docker engine pipe | Used scoped Docker execution permission; engine and SmartCRM containers verified | RESOLVED |
| MinIO console returned an empty response | The 2026.7.17 fork accepted `--console-address` but did not listen on port 9001; only its S3 API was active | Tested 2025.4.22 against an isolated copy (92 objects), pinned both MinIO services to it, set the browser redirect URL, and retained a pre-change backup volume | CORRECTED |

