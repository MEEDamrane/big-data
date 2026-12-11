# SmartCRM 360° — Project Status

Last update: 2026-12-09 (Africa/Casablanca)

| Sprint | Status | Progress | Evidence |
|---|---|---:|---|
| 1 — Core infrastructure | VALIDATED | 92% | PostgreSQL, Kafka, Connect/Debezium, Spark, Delta and MinIO tested; Olist real archive pending |
| 2 — Data and operational CRM | VALIDATED_SYNTHETIC | 90% | 14-table CRM schema; deterministic synthetic seed loaded; real Olist pending |
| 3 — CDC and streaming | IN_PROGRESS | 75% | Connector/task RUNNING; INSERT/UPDATE confirmed; DELETE emitted but final keyed assertion pending |
| 4 — Medallion and quality | VALIDATED_BASELINE | 80% | Bronze/Silver/Gold and quarantine tested; Great Expectations pending |
| 5 — Analytics and Customer 360 | IN_PROGRESS | 65% | PostgreSQL cube and Delta Customer 360 tested; Spark SQL advanced cube pending |
| 6 — MLlib and MLflow | BLOCKED_EXTERNAL | 20% | RFM MLlib job implemented; training blocked by NumPy wheel network socket policy; MLflow pending |
| 7 — Airflow and Superset | TODO | 0% | — |
| 8 — Monitoring and governance | TODO | 0% | — |
| 9 — Final validation and delivery | TODO | 0% | — |
| CRM web application | TODO | 0% | Starts after mandatory sprints |

## Current verified platform

- Host profile: Windows 11, WSL2, 15.71 GB RAM, 16 logical CPUs.
- SmartCRM PostgreSQL: host port 55432.
- Kafka: KRaft, host port 9092.
- Spark: 3.5.7 with Delta Lake 3.3.2.
- Object store: MinIO-compatible service with persisted `lakehouse`, `mlflow` and `checkpoints` buckets.
- Last unit test result: 2 passed.
- Persistence test: PostgreSQL rows, Kafka messages and Delta rows survived restart.
- Data provenance for current metrics: `SYNTHETIC` only; no Olist-real result is claimed.
- Medallion validation: Bronze 32,099; Silver orders 10,002; Gold Customer 360 2,502; quality gate passed.
- PostgreSQL analytics validation: 2,502 Customer 360 rows, 459 cube rows, zero duplicates/negative LTV.
- Docker engine access is restored. MinIO Console was repaired with a tested, volume-compatible pinned image; the NumPy wheel download remains the external ML blocker.
- Windows lifecycle scripts now start, stop, restart, diagnose and open the verified core platform without deleting volumes.

## Resume command

```powershell
cd C:\Users\moham\Desktop\big-data\smartcrm-bigdata
docker compose -f docker-compose.yml -f docker-compose.16gb.yml --profile core ps
```

