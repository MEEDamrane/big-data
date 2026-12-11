#!/usr/bin/env python3
"""Dependency-light quality gate; outputs machine-readable metrics and fails on critical rules."""
import json
from pyspark.sql import SparkSession, functions as F

spark = SparkSession.builder.appName("smartcrm-quality-gate").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")
df = spark.read.format("delta").load("s3a://lakehouse/gold/customer360")
total = df.count()
metrics = {
    "rows": total,
    "duplicate_customer_ids": df.groupBy("customer_id").count().filter("count > 1").count(),
    "null_customer_ids": df.filter(F.col("customer_id").isNull()).count(),
    "negative_lifetime_values": df.filter(F.col("lifetime_value") < 0).count(),
    "invalid_review_scores": df.filter((F.col("average_review_score") < 1) | (F.col("average_review_score") > 5)).count(),
}
metrics["success"] = total > 0 and all(metrics[k] == 0 for k in metrics if k not in {"rows", "success"})
print("SMARTCRM_QUALITY=" + json.dumps(metrics, sort_keys=True))
spark.stop()
if not metrics["success"]:
    raise SystemExit(1)
