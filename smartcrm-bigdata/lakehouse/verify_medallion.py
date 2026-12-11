#!/usr/bin/env python3
"""Read every Medallion output independently and print deterministic evidence."""
import json
from pyspark.sql import SparkSession, functions as F

spark = SparkSession.builder.appName("smartcrm-verify-medallion").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")
paths = {
    "bronze": "s3a://lakehouse/bronze/cdc_events",
    "silver_customers": "s3a://lakehouse/silver/customers",
    "silver_orders": "s3a://lakehouse/silver/orders",
    "silver_payments": "s3a://lakehouse/silver/payments",
    "silver_reviews": "s3a://lakehouse/silver/reviews",
    "silver_leads": "s3a://lakehouse/silver/leads",
    "silver_opportunities": "s3a://lakehouse/silver/opportunities",
    "quarantine": "s3a://lakehouse/quarantine/cdc_events",
    "gold_customer360": "s3a://lakehouse/gold/customer360",
    "gold_daily_sales": "s3a://lakehouse/gold/daily_sales",
}
counts = {name: spark.read.format("delta").load(path).count() for name, path in paths.items()}
c360 = spark.read.format("delta").load(paths["gold_customer360"])
quality = {
    "duplicate_customer_ids": c360.groupBy("customer_id").count().filter("count > 1").count(),
    "null_customer_ids": c360.filter(F.col("customer_id").isNull()).count(),
    "negative_lifetime_values": c360.filter(F.col("lifetime_value") < 0).count(),
}
ok = counts["bronze"] > 0 and counts["gold_customer360"] > 0 and all(v == 0 for v in quality.values())
print("SMARTCRM_MEDALLION=" + json.dumps({"counts": counts, "quality": quality, "success": ok}, sort_keys=True))
spark.stop()
if not ok:
    raise SystemExit(1)
