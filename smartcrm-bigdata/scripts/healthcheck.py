#!/usr/bin/env python3
"""Check public HTTP/TCP endpoints without changing platform state."""
from __future__ import annotations

import json
import socket
import urllib.request

TARGETS = {
    "postgres": ("tcp", "127.0.0.1", 55432, None),
    "kafka": ("tcp", "127.0.0.1", 9092, None),
    "kafka_connect": ("http", "127.0.0.1", 8083, "/connector-plugins"),
    "kafka_ui": ("http", "127.0.0.1", 8085, "/actuator/health"),
    "spark_master": ("http", "127.0.0.1", 8080, "/"),
    "minio": ("http", "127.0.0.1", 9000, "/minio/health/live"),
    "minio_console": ("http", "127.0.0.1", 9001, "/"),
}


def check(kind: str, host: str, port: int, path: str | None) -> tuple[bool, str]:
    try:
        if kind == "tcp":
            with socket.create_connection((host, port), timeout=3):
                return True, "TCP reachable"
        with urllib.request.urlopen(f"http://{host}:{port}{path}", timeout=5) as response:
            return 200 <= response.status < 400, f"HTTP {response.status}"
    except Exception as exc:
        return False, str(exc)


def main() -> int:
    results = {name: dict(zip(("ok", "detail"), check(*target))) for name, target in TARGETS.items()}
    print(json.dumps(results, indent=2))
    return 0 if all(item["ok"] for item in results.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())

