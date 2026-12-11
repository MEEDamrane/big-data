# ADR-001 — Socle technique du Sprint 1

## Statut

Accepté pour validation locale.

## Décisions

- PostgreSQL 16.6 avec réplication logique.
- Kafka 3.9.0 mono-nœud KRaft, trois listeners distincts.
- Debezium Connect 3.0.8.Final, construit et testé avec Kafka 3.9.
- Spark 3.5.7, Java 17, Scala 2.12 et Delta Lake 3.3.2.
- MinIO avec trois buckets séparant lakehouse, artefacts MLflow futurs et checkpoints.
- L'image communautaire officielle ayant été retirée des registres publics en 2026, le déploiement utilise le rebuild open source épinglé `soldevelo/minio:2026.7.17`; sa provenance devra être réévaluée avant toute mise en production.
- Profil de ressources 16 Go par défaut ; profil 32 Go disponible.

## Conséquences

Le déploiement est adapté au développement et à la soutenance, pas à une production distribuée. Le facteur de réplication Kafka est volontairement égal à un. L'ajout d'Airflow, Superset et OpenMetadata se fera dans des profils ultérieurs afin de ne pas saturer la machine.

