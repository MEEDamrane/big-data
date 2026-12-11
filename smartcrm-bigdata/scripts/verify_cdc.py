#!/usr/bin/env python3
from __future__ import annotations
import argparse, json, uuid
from kafka import KafkaConsumer


def main() -> int:
    p=argparse.ArgumentParser(); p.add_argument("--marker",required=True); p.add_argument("--timeout-ms",type=int,default=30000); args=p.parse_args()
    topics=["smartcrm.crm.customers","smartcrm.crm.orders"]
    consumer=KafkaConsumer(*topics,bootstrap_servers="localhost:9092",auto_offset_reset="earliest",consumer_timeout_ms=args.timeout_ms,group_id=f"cdc-verify-{uuid.uuid4()}",value_deserializer=lambda b: json.loads(b) if b else None)
    operations=[]
    for record in consumer:
        value=record.value
        if not value: continue
        payload=value.get("payload",value); after=payload.get("after") or {}; before=payload.get("before") or {}
        if args.marker in json.dumps(after) or args.marker in json.dumps(before): operations.append({"topic":record.topic,"op":payload.get("op")})
    consumer.close(); ops={item["op"] for item in operations}
    if not {"c","u"}.issubset(ops): raise RuntimeError(f"Expected create/update operations, got {operations}")
    print(json.dumps(operations,indent=2)); return 0


if __name__=="__main__": raise SystemExit(main())
