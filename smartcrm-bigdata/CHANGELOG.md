# Changelog

## 2026-12-09 — MinIO console and Windows lifecycle

- Replaced the incompatible MinIO 2026.7.17 fork with tested `soldevelo/minio:2025.4.22` for both server and initializer.
- Preserved the original data and retained a named pre-change backup volume.
- Added executable start, stop, restart, check, browser-opening and batch scripts for Windows.
- Added MinIO Console to the real endpoint health check.

## Unreleased

### Added

- Docker Compose core platform with 16 GB and 32 GB profiles.
- PostgreSQL 16, Kafka 3.9 KRaft, Debezium 3.0.8, Kafka UI, Spark 3.5.7, Delta 3.3.2 and MinIO-compatible storage.
- Environment, health, infrastructure and persistence verification scripts.
- Olist ZIP validation/profiling and deterministic synthetic fallback.
- Initial project tracking documents.

### Fixed

- Moved SmartCRM PostgreSQL from host port 5432 to 55432 to preserve an existing service.
- Replaced removed upstream MinIO registry image with a pinned open-source rebuild.
- Prevented Delta Python from upgrading the Spark runtime.
- Moved Ivy cache to a writable container path.
- Moved Pytest temporary data inside the repository sandbox.

