#!/usr/bin/env python3
from __future__ import annotations
import json, os, subprocess, uuid
import psycopg
from kafka import KafkaConsumer


def main() -> int:
    port = os.getenv("POSTGRES_HOST_PORT", "55432")
    dsn = f"postgresql://smartcrm:{os.environ['POSTGRES_PASSWORD']}@localhost:{port}/smartcrm"
    with psycopg.connect(dsn) as connection, connection.cursor() as cursor:
        cursor.execute("SELECT count(*) FROM audit.infrastructure_probe WHERE probe_value LIKE 'sprint1-%'")
        postgres_rows = cursor.fetchone()[0]
    if postgres_rows < 1:
        raise RuntimeError("PostgreSQL persistence probe is missing")

    consumer = KafkaConsumer("smartcrm.infrastructure.verify", bootstrap_servers="localhost:9092", auto_offset_reset="earliest", consumer_timeout_ms=10000, group_id=f"persistence-{uuid.uuid4()}")
    kafka_messages = sum(1 for _ in consumer)
    consumer.close()
    if kafka_messages < 1:
        raise RuntimeError("Kafka persisted topic contains no messages")

    command = ["docker", "exec", "smartcrm-spark-master", "/opt/spark/bin/spark-submit", "--master", "local[2]", "/opt/smartcrm/scripts/verify_delta_persistence.py"]
    result = subprocess.run(command, capture_output=True, text=True, timeout=300, check=False)
    if result.returncode:
        raise RuntimeError(result.stdout + "\n" + result.stderr)
    delta = json.loads(result.stdout.split("SMARTCRM_RESULT=")[-1].splitlines()[0])
    print(json.dumps({"postgres_rows_after_restart": postgres_rows, "kafka_messages_after_restart": kafka_messages, "delta": delta}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
