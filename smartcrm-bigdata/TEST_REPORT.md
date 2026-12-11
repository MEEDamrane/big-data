# Test Report

## Sprint 1 — 2026-12-09

| Test | Result | Measured output |
|---|---|---|
| Compose resolution | PASSED | Configuration parsed successfully |
| HTTP/TCP health | PASSED | Six public endpoints reachable |
| PostgreSQL write | PASSED | Probe rows inserted |
| Kafka topic | PASSED | `smartcrm.infrastructure.verify` created |
| Kafka produce/consume | PASSED | Marker consumed |
| Debezium plugin | PASSED | PostgreSQL connector listed by Kafka Connect |
| Spark processing | PASSED | Spark 3.5.7 session executed |
| Delta on MinIO | PASSED | Two rows written and read from `s3a://lakehouse/sprint1/delta_probe` |
| Persistence | PASSED | 2 SQL probes, 2 Kafka messages and 2 Delta rows after restart |
| Unit tests | PASSED | 2 passed in 3.19 seconds |
| Real Olist archive | BLOCKED | Kaggle CLI/credentials unavailable; manual ZIP flow documented |

No benchmark result is reported until it has been measured by a versioned script.

## Sprints 2-6 — 2026-12-09

| Test | Result | Measured output |
|---|---|---|
| CRM relational seed | PASSED | 2,500 customers, 10,000 orders plus CRM entities; origin `SYNTHETIC` |
| Debezium INSERT/UPDATE | PASSED | Marker observed with operations `c` and `u` |
| Debezium DELETE scenario | PARTIAL | Database delete executed; keyed Kafka `d` assertion interrupted by execution approval limit |
| Bronze CDC | PASSED | 32,099 Delta rows on MinIO |
| Silver current state | PASSED | customers 2,502; orders 10,002; payments 10,000; reviews 8,593 |
| Gold Customer 360 | PASSED | 2,502 customers and 835 daily aggregates |
| Medallion quality gate | PASSED | zero duplicate IDs, null IDs and negative lifetime values |
| PostgreSQL analytics | PASSED | 2,502 Customer 360 rows; 459 cube rows |
| Spark MLlib import | FAILED | `ModuleNotFoundError: numpy` in current Spark image |
| NumPy online image rebuild | BLOCKED | self-signed interception during build, then outbound socket denied (`WinError 10013`) |
| NumPy offline supply chain | IMPLEMENTED_NOT_RUN | PyPI wheel filename/size/SHA-256 pinned; verified-TLS downloader and image hash check added |
| Python compile check | PASSED | `compileall` completed for scripts, lakehouse, ML and quality modules |
| Unit tests after changes | PASSED | 2 passed in 3.41 seconds using isolated local temp directory |

All counts above are produced from synthetic test data. They are not Olist-real results.

## MinIO repair and Windows launch — 2026-12-09

| Test | Result | Measured output |
|---|---|---|
| Root cause | CONFIRMED | 2026.7.17 accepted `--console-address` but port 9001 was refused inside the container |
| Compatibility test | PASSED | 2025.4.22 served `MinIO Console` HTTP 200 against an isolated copy containing 92 objects |
| Backup | CREATED | `smartcrm_minio_backup_before_2025_4_22`, 166 files, 22.6 MiB; retained |
| Console after repair | PASSED | `http://localhost:9001/`, HTTP 200, 1,309-byte HTML response |
| S3 authentication | PASSED | `mc admin info`: one drive online, three buckets |
| Object round trip | PASSED | 33-byte object written, stat-ed and read from `lakehouse/health/minio-roundtrip.txt` |
| Delta after repair | PASSED | Spark 3.5.7 read two persisted rows from `s3a://lakehouse/sprint1/delta_probe` |
| Active infrastructure | PASSED | PostgreSQL probe 3; Kafka marker consumed; Debezium plugin present; Spark/Delta/MinIO passed |
| Medallion after repair | PASSED | Bronze 32,099; Silver orders 10,002; Gold Customer 360 2,502; quality success true |
| Startup automation | PASSED | `START_SMARTCRM.ps1 -SkipOpen` completed; connector and task RUNNING |
| Diagnostic automation | PASSED | `CHECK_SMARTCRM.ps1` completed with all core endpoints and MinIO Console true |
| Browser opening | PASSED | Kafka UI, Spark, MinIO and Kafka Connect opened using explicit Windows URLs |

