#!/usr/bin/env python3
"""Idempotently load synthetic/Olist-compatible CSV files into operational CRM."""
from __future__ import annotations
import argparse, os
from pathlib import Path
import pandas as pd
import psycopg


def rows(frame, columns):
    return [tuple(None if pd.isna(v) else v.item() if hasattr(v, "item") else v for v in record) for record in frame[columns].itertuples(index=False, name=None)]


def main() -> int:
    p=argparse.ArgumentParser(); p.add_argument("path",type=Path,nargs="?",default=Path("data/synthetic/development")); args=p.parse_args()
    port=os.getenv("POSTGRES_HOST_PORT","55432"); password=os.environ["POSTGRES_PASSWORD"]
    with psycopg.connect(f"postgresql://smartcrm:{password}@localhost:{port}/smartcrm") as conn, conn.cursor() as cur:
        customers=pd.read_csv(args.path/"customers.csv")
        cur.executemany("""INSERT INTO crm.customers(customer_unique_id,city,state,zip_code_prefix,origin) VALUES(%s,%s,%s,%s,%s) ON CONFLICT(customer_unique_id) DO UPDATE SET city=EXCLUDED.city,state=EXCLUDED.state,zip_code_prefix=EXCLUDED.zip_code_prefix,origin=EXCLUDED.origin""",rows(customers,["customer_unique_id","customer_city","customer_state","customer_zip_code_prefix","data_origin"]))
        products=pd.read_csv(args.path/"products.csv")
        cur.executemany("""INSERT INTO crm.products(product_id,category_name,weight_g,length_cm,height_cm,width_cm,origin) VALUES(%s,%s,%s,%s,%s,%s,%s) ON CONFLICT(product_id) DO UPDATE SET category_name=EXCLUDED.category_name,origin=EXCLUDED.origin""",rows(products,["product_id","product_category_name","product_weight_g","product_length_cm","product_height_cm","product_width_cm","data_origin"]))
        sellers=pd.read_csv(args.path/"sellers.csv")
        cur.executemany("""INSERT INTO crm.sellers(seller_id,city,state,zip_code_prefix,origin) VALUES(%s,%s,%s,%s,%s) ON CONFLICT(seller_id) DO UPDATE SET city=EXCLUDED.city,state=EXCLUDED.state,origin=EXCLUDED.origin""",rows(sellers,["seller_id","seller_city","seller_state","seller_zip_code_prefix","data_origin"]))
        cur.execute("SELECT customer_unique_id,customer_id FROM crm.customers"); cmap=dict(cur.fetchall())
        orders=pd.read_csv(args.path/"orders.csv")
        order_records=[]
        for r in orders.itertuples(index=False): order_records.append((r.order_id,cmap[r.customer_unique_id],r.order_status,r.order_purchase_timestamp,r.order_approved_at,r.order_delivered_carrier_date,r.order_delivered_customer_date,r.order_estimated_delivery_date,r.data_origin))
        cur.executemany("""INSERT INTO crm.orders(order_id,customer_id,status,purchased_at,approved_at,delivered_carrier_at,delivered_customer_at,estimated_delivery_at,origin) VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s) ON CONFLICT(order_id) DO UPDATE SET status=EXCLUDED.status,updated_at=now()""",order_records)
        items=pd.read_csv(args.path/"order_items.csv")
        cur.executemany("""INSERT INTO crm.order_items(order_id,order_item_id,product_id,seller_id,shipping_limit_at,price,freight_value,origin) VALUES(%s,%s,%s,%s,%s,%s,%s,%s) ON CONFLICT(order_id,order_item_id) DO UPDATE SET price=EXCLUDED.price,freight_value=EXCLUDED.freight_value""",rows(items,["order_id","order_item_id","product_id","seller_id","shipping_limit_date","price","freight_value","data_origin"]))
        payments=pd.read_csv(args.path/"payments.csv")
        cur.executemany("""INSERT INTO crm.payments(order_id,payment_sequential,payment_type,installments,payment_value,origin) VALUES(%s,%s,%s,%s,%s,%s) ON CONFLICT(order_id,payment_sequential) DO UPDATE SET payment_value=EXCLUDED.payment_value""",rows(payments,["order_id","payment_sequential","payment_type","payment_installments","payment_value","data_origin"]))
        reviews=pd.read_csv(args.path/"reviews.csv")
        cur.executemany("""INSERT INTO crm.reviews(review_id,order_id,score,title,message,created_at_source,answered_at,origin) VALUES(%s,%s,%s,%s,%s,%s,%s,%s) ON CONFLICT(review_id,order_id) DO UPDATE SET score=EXCLUDED.score""",rows(reviews,["review_id","order_id","review_score","review_comment_title","review_comment_message","review_creation_date","review_answer_timestamp","data_origin"]))
        campaigns=pd.read_csv(args.path/"campaigns.csv")
        cur.executemany("""INSERT INTO crm.campaigns(campaign_id,name,channel,starts_at,ends_at,budget_brl,origin) VALUES(%s,%s,%s,%s,%s,%s,%s) ON CONFLICT(campaign_id) DO UPDATE SET name=EXCLUDED.name""",rows(campaigns,["campaign_id","name","channel","starts_at","ends_at","budget_brl","data_origin"]))
        leads=pd.read_csv(args.path/"leads.csv")
        cur.executemany("""INSERT INTO crm.leads(lead_id,source_channel,status,acquired_at,seller_prospect,origin) VALUES(%s,%s,%s,%s,%s,%s) ON CONFLICT(lead_id) DO UPDATE SET status=EXCLUDED.status""",rows(leads,["lead_id","source_channel","status","acquired_at","seller_prospect","data_origin"]))
        opportunities=pd.read_csv(args.path/"opportunities.csv")
        cur.executemany("""INSERT INTO crm.opportunities(opportunity_id,lead_id,stage,expected_value,probability,opened_at,origin) VALUES(%s,%s,%s,%s,%s,%s,%s) ON CONFLICT(opportunity_id) DO UPDATE SET stage=EXCLUDED.stage,probability=EXCLUDED.probability""",rows(opportunities,["opportunity_id","lead_id","stage","expected_value","probability","opened_at","data_origin"]))
        interactions=pd.read_csv(args.path/"interactions.csv")
        irecords=[(r.interaction_id,cmap[r.customer_unique_id],r.campaign_id,r.channel,r.interaction_type,r.occurred_at,r.sentiment,r.data_origin) for r in interactions.itertuples(index=False)]
        cur.executemany("""INSERT INTO crm.interactions(interaction_id,customer_id,campaign_id,channel,interaction_type,occurred_at,sentiment,origin) VALUES(%s,%s,%s,%s,%s,%s,%s,%s) ON CONFLICT(interaction_id) DO UPDATE SET sentiment=EXCLUDED.sentiment""",irecords)
        tickets=pd.read_csv(args.path/"support_tickets.csv")
        trecords=[(r.ticket_id,cmap[r.customer_unique_id],r.order_id,r.category,r.priority,r.status,r.opened_at,r.data_origin) for r in tickets.itertuples(index=False)]
        cur.executemany("""INSERT INTO crm.support_tickets(ticket_id,customer_id,order_id,category,priority,status,opened_at,origin) VALUES(%s,%s,%s,%s,%s,%s,%s,%s) ON CONFLICT(ticket_id) DO UPDATE SET status=EXCLUDED.status""",trecords)
        conn.commit()
        cur.execute("SELECT table_name FROM information_schema.tables WHERE table_schema='crm' AND table_type='BASE TABLE' ORDER BY table_name")
        counts={};
        for (table,) in cur.fetchall(): cur.execute(f'SELECT count(*) FROM crm."{table}"'); counts[table]=cur.fetchone()[0]
    print(counts); return 0


if __name__=="__main__": raise SystemExit(main())
