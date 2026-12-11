#!/usr/bin/env python3
"""Sprint 1 end-to-end checks. Every result is measured, never assumed."""
from __future__ import annotations

import json
import os
import subprocess
import time
import uuid

import psycopg
from kafka import KafkaConsumer, KafkaProducer


def run(command: list[str], timeout: int = 120) -> str:
    result = subprocess.run(command, capture_output=True, text=True, timeout=timeout, check=False)
    if result.returncode:
        raise RuntimeError(f"Command failed ({result.returncode}): {' '.join(command)}\nSTDOUT:\n{result.stdout}\nSTDERR:\n{result.stderr}")
    return result.stdout.strip()


def main() -> int:
    results: dict[str, object] = {}
    password = os.environ["POSTGRES_PASSWORD"]
    postgres_port = os.getenv("POSTGRES_HOST_PORT", "55432")
    dsn = f"postgresql://smartcrm:{password}@localhost:{postgres_port}/smartcrm"
    marker = f"sprint1-{uuid.uuid4()}"
    with psycopg.connect(dsn) as connection:
        with connection.cursor() as cursor:
            cursor.execute("INSERT INTO audit.infrastructure_probe(probe_value) VALUES (%s) RETURNING id", (marker,))
            probe_id = cursor.fetchone()[0]
        connection.commit()
    results["postgres"] = {"ok": True, "probe_id": probe_id, "marker": marker}

    topic = "smartcrm.infrastructure.verify"
    run(["docker", "exec", "smartcrm-kafka", "/opt/kafka/bin/kafka-topics.sh", "--bootstrap-server", "kafka:29092", "--create", "--if-not-exists", "--topic", topic, "--partitions", "1", "--replication-factor", "1"])
    producer = KafkaProducer(bootstrap_servers="localhost:9092", value_serializer=lambda value: json.dumps(value).encode())
    producer.send(topic, {"marker": marker}).get(timeout=20)
    producer.flush()
    consumer = KafkaConsumer(topic, bootstrap_servers="localhost:9092", auto_offset_reset="earliest", consumer_timeout_ms=10000, group_id=f"verify-{uuid.uuid4()}")
    received = any(json.loads(record.value)["marker"] == marker for record in consumer)
    consumer.close()
    if not received:
        raise RuntimeError("Kafka message was not consumed")
    results["kafka"] = {"ok": True, "topic": topic, "marker_received": True}

    plugins = json.loads(run(["curl", "-fsS", "http://localhost:8083/connector-plugins"]))
    has_debezium = any("PostgresConnector" in plugin["class"] for plugin in plugins)
    if not has_debezium:
        raise RuntimeError("Debezium PostgreSQL plugin not found")
    results["kafka_connect_debezium"] = {"ok": True, "postgres_plugin": True}

    spark_output = run(["docker", "exec", "smartcrm-spark-master", "/opt/spark/bin/spark-submit", "--master", "local[2]", "/opt/smartcrm/scripts/verify_spark_delta.py"], 300)
    results["spark_delta_minio"] = json.loads(spark_output.split("SMARTCRM_RESULT=")[-1].splitlines()[0])
    print(json.dumps(results, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

