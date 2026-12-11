#!/usr/bin/env python3
"""Register/update Debezium while injecting secrets only from the environment."""
from __future__ import annotations
import json, os, time
from pathlib import Path
import requests


def main() -> int:
    payload=json.loads(Path("infrastructure/debezium/postgres-connector.template.json").read_text(encoding="utf-8"))
    payload["config"]["database.password"]=os.environ["POSTGRES_PASSWORD"]
    name=payload["name"]; base=os.getenv("KAFKA_CONNECT_URL","http://localhost:8083")
    response=requests.put(f"{base}/connectors/{name}/config",json=payload["config"],timeout=30)
    response.raise_for_status()
    for _ in range(30):
        status=requests.get(f"{base}/connectors/{name}/status",timeout=30)
        if status.status_code == 200:
            body=status.json()
            if body.get("connector",{}).get("state") == "RUNNING" and all(task.get("state") == "RUNNING" for task in body.get("tasks",[])):
                print(json.dumps(body,indent=2)); return 0
        time.sleep(1)
    raise RuntimeError(f"Connector did not become RUNNING: {status.text}")


if __name__=="__main__": raise SystemExit(main())

