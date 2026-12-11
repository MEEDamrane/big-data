#!/usr/bin/env python3
"""Create genuine operational changes for CDC verification."""
from __future__ import annotations
import argparse, json, os, time, uuid
import psycopg


def main() -> int:
    p=argparse.ArgumentParser(); p.add_argument("--delete",action="store_true"); p.add_argument("--delay",type=float,default=.5); args=p.parse_args()
    token=uuid.uuid4().hex[:12]; unique=f"cdc_customer_{token}"; order=f"cdc_order_{token}"
    dsn=f"postgresql://smartcrm:{os.environ['POSTGRES_PASSWORD']}@localhost:{os.getenv('POSTGRES_HOST_PORT','55432')}/smartcrm"
    with psycopg.connect(dsn) as conn, conn.cursor() as cur:
        cur.execute("INSERT INTO crm.customers(customer_unique_id,city,state,origin) VALUES(%s,'Casablanca','SP','SYNTHETIC') RETURNING customer_id",(unique,)); customer_id=cur.fetchone()[0]; conn.commit(); time.sleep(args.delay)
        cur.execute("UPDATE crm.customers SET city='Rabat' WHERE customer_id=%s",(customer_id,)); conn.commit(); time.sleep(args.delay)
        cur.execute("INSERT INTO crm.orders(order_id,customer_id,status,purchased_at,origin) VALUES(%s,%s,'created',now(),'SYNTHETIC')",(order,customer_id)); conn.commit(); time.sleep(args.delay)
        if args.delete:
            cur.execute("DELETE FROM crm.orders WHERE order_id=%s",(order,)); cur.execute("DELETE FROM crm.customers WHERE customer_id=%s",(customer_id,)); conn.commit()
    print(json.dumps({"customer_unique_id":unique,"order_id":order,"delete_executed":args.delete})); return 0


if __name__=="__main__": raise SystemExit(main())

