#!/usr/bin/env python3
"""Generate deterministic, relational and explicitly synthetic CRM data."""
from __future__ import annotations
import argparse, json
from pathlib import Path
import numpy as np
import pandas as pd
from faker import Faker

PROFILES = {"development": 10_000, "test": 100_000, "standard": 1_000_000, "bigdata": 10_000_000}
STATES = ["SP", "RJ", "MG", "PR", "SC", "RS", "BA", "PE"]
CATEGORIES = ["beleza_saude", "cama_mesa_banho", "esporte_lazer", "informatica", "moveis_decoracao", "telefonia", "brinquedos", "livros"]


def save(frame, output, name):
    path = output / f"{name}.csv"; frame.to_csv(path, index=False)
    return {"file": path.name, "rows": len(frame), "bytes": path.stat().st_size}


def main() -> int:
    p = argparse.ArgumentParser(); p.add_argument("--profile", choices=PROFILES, default="development"); p.add_argument("--events", type=int); p.add_argument("--seed", type=int, default=360); p.add_argument("--output", type=Path)
    args = p.parse_args(); events = args.events or PROFILES[args.profile]
    if events < 1: raise SystemExit("--events must be positive")
    output = args.output or Path("data/synthetic") / args.profile; output.mkdir(parents=True, exist_ok=True)
    fake = Faker("pt_BR"); Faker.seed(args.seed); rng = np.random.default_rng(args.seed); origin = "SYNTHETIC"
    nc, npd, ns = max(100, events // 4), max(50, min(events // 8, 50_000)), max(20, min(events // 100, 5_000))
    customers = pd.DataFrame({"customer_unique_id":[f"syn_c_{i:08d}" for i in range(nc)],"customer_city":[fake.city() for _ in range(nc)],"customer_state":rng.choice(STATES,nc),"customer_zip_code_prefix":rng.integers(1000,99999,nc).astype(str),"data_origin":origin})
    products = pd.DataFrame({"product_id":[f"syn_p_{i:08d}" for i in range(npd)],"product_category_name":rng.choice(CATEGORIES,npd),"product_weight_g":np.round(rng.lognormal(7,.8,npd),2),"product_length_cm":rng.integers(5,100,npd),"product_height_cm":rng.integers(2,80,npd),"product_width_cm":rng.integers(5,100,npd),"data_origin":origin})
    sellers = pd.DataFrame({"seller_id":[f"syn_s_{i:06d}" for i in range(ns)],"seller_city":[fake.city() for _ in range(ns)],"seller_state":rng.choice(STATES,ns),"seller_zip_code_prefix":rng.integers(1000,99999,ns).astype(str),"data_origin":origin})
    purchased = pd.Timestamp("2024-01-01") + pd.to_timedelta(rng.integers(0,365*86400,events),unit="s")
    orders = pd.DataFrame({"order_id":[f"syn_o_{i:010d}" for i in range(events)],"customer_unique_id":rng.choice(customers.customer_unique_id,events),"order_status":rng.choice(["delivered","shipped","canceled"],events,p=[.91,.07,.02]),"order_purchase_timestamp":purchased,"order_approved_at":purchased+pd.to_timedelta(rng.integers(60,86400,events),unit="s"),"order_delivered_carrier_date":purchased+pd.to_timedelta(rng.integers(1,5,events),unit="D"),"order_delivered_customer_date":purchased+pd.to_timedelta(rng.integers(3,20,events),unit="D"),"order_estimated_delivery_date":purchased+pd.to_timedelta(rng.integers(10,25,events),unit="D"),"data_origin":origin})
    price = np.round(rng.lognormal(4.5,.7,events),2)
    items = pd.DataFrame({"order_id":orders.order_id,"order_item_id":1,"product_id":rng.choice(products.product_id,events),"seller_id":rng.choice(sellers.seller_id,events),"shipping_limit_date":purchased+pd.Timedelta(days=5),"price":price,"freight_value":np.round(np.maximum(4,price*rng.uniform(.04,.18,events)),2),"data_origin":origin})
    payments = pd.DataFrame({"order_id":orders.order_id,"payment_sequential":1,"payment_type":rng.choice(["credit_card","boleto","voucher","debit_card"],events,p=[.74,.18,.05,.03]),"payment_installments":rng.integers(1,13,events),"payment_value":np.round(items.price+items.freight_value,2),"data_origin":origin})
    mask=rng.random(events)<.86; reviewed=orders.loc[mask].reset_index(drop=True)
    reviews=pd.DataFrame({"review_id":[f"syn_r_{i:010d}" for i in range(len(reviewed))],"order_id":reviewed.order_id,"review_score":rng.choice([1,2,3,4,5],len(reviewed),p=[.08,.07,.12,.25,.48]),"review_comment_title":"synthetic review","review_comment_message":"Generated for SmartCRM testing","review_creation_date":pd.to_datetime(reviewed.order_purchase_timestamp)+pd.Timedelta(days=20),"review_answer_timestamp":pd.to_datetime(reviewed.order_purchase_timestamp)+pd.Timedelta(days=21),"data_origin":origin})
    nlead=max(100,events//20); ncamp=max(4,min(40,events//1000)); nint=max(100,events//2); nt=max(50,events//50)
    campaigns=pd.DataFrame({"campaign_id":[f"syn_cmp_{i:04d}" for i in range(ncamp)],"name":[f"Synthetic campaign {i}" for i in range(ncamp)],"channel":rng.choice(["email","social","search","affiliate"],ncamp),"starts_at":pd.date_range("2024-01-01",periods=ncamp,freq="7D"),"ends_at":pd.date_range("2024-01-31",periods=ncamp,freq="7D"),"budget_brl":np.round(rng.uniform(1000,20000,ncamp),2),"data_origin":origin})
    leads=pd.DataFrame({"lead_id":[f"syn_l_{i:08d}" for i in range(nlead)],"source_channel":rng.choice(["organic_search","paid_search","social","referral"],nlead),"status":rng.choice(["new","qualified","contacted","converted","lost"],nlead),"acquired_at":pd.Timestamp("2024-01-01")+pd.to_timedelta(rng.integers(0,365,nlead),unit="D"),"seller_prospect":True,"data_origin":origin})
    opportunities=pd.DataFrame({"opportunity_id":[f"syn_op_{i:08d}" for i in range(nlead)],"lead_id":leads.lead_id,"stage":rng.choice(["prospecting","qualification","proposal","negotiation","won","lost"],nlead),"expected_value":np.round(rng.lognormal(7,.8,nlead),2),"probability":np.round(rng.uniform(0,1,nlead),4),"opened_at":leads.acquired_at,"data_origin":origin})
    interactions=pd.DataFrame({"interaction_id":[f"syn_i_{i:010d}" for i in range(nint)],"customer_unique_id":rng.choice(customers.customer_unique_id,nint),"campaign_id":rng.choice(campaigns.campaign_id,nint),"channel":rng.choice(["email","web","phone","chat"],nint),"interaction_type":rng.choice(["open","click","call","visit","reply"],nint),"occurred_at":pd.Timestamp("2024-01-01")+pd.to_timedelta(rng.integers(0,365*24,nint),unit="h"),"sentiment":np.round(rng.uniform(-1,1,nint),4),"data_origin":origin})
    tickets=pd.DataFrame({"ticket_id":[f"syn_t_{i:08d}" for i in range(nt)],"customer_unique_id":rng.choice(customers.customer_unique_id,nt),"order_id":rng.choice(orders.order_id,nt),"category":rng.choice(["delivery","payment","product","refund"],nt),"priority":rng.choice(["low","medium","high","critical"],nt,p=[.45,.4,.13,.02]),"status":rng.choice(["open","in_progress","resolved","closed"],nt),"opened_at":pd.Timestamp("2024-01-01")+pd.to_timedelta(rng.integers(0,365*24,nt),unit="h"),"data_origin":origin})
    frames={"customers":customers,"products":products,"sellers":sellers,"orders":orders,"order_items":items,"payments":payments,"reviews":reviews,"campaigns":campaigns,"leads":leads,"opportunities":opportunities,"interactions":interactions,"support_tickets":tickets}
    manifest={"profile":args.profile,"events":events,"seed":args.seed,"origin":origin,"files":[save(v,output,k) for k,v in frames.items()]}; (output/"manifest.json").write_text(json.dumps(manifest,indent=2),encoding="utf-8"); print(json.dumps(manifest,indent=2)); return 0


if __name__ == "__main__": raise SystemExit(main())
