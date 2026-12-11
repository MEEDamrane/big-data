#!/usr/bin/env python3
"""Build current-state Silver Delta tables and an explicit quarantine from Bronze CDC."""
from pyspark.sql import SparkSession, Window, functions as F

spark = SparkSession.builder.appName("smartcrm-silver").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")
bronze = spark.read.format("delta").load("s3a://lakehouse/bronze/cdc_events")

entity = F.regexp_extract("topic", r"smartcrm\.crm\.([^.]+)$", 1)
payload = F.col("payload_raw")
base = (bronze
    .withColumn("entity", entity)
    .withColumn("op", F.get_json_object(payload, "$.payload.op"))
    .withColumn("after_json", F.get_json_object(payload, "$.payload.after"))
    .withColumn("before_json", F.get_json_object(payload, "$.payload.before"))
    .withColumn("record_json", F.coalesce("after_json", "before_json")))

invalid = base.filter(
    F.col("payload_raw").isNull() |
    (~F.col("op").isin("r", "c", "u", "d")) |
    (F.col("entity") == "") |
    F.col("record_json").isNull()
)
invalid.write.format("delta").mode("overwrite").option("overwriteSchema", "true").save(
    "s3a://lakehouse/quarantine/cdc_events"
)

valid = base.join(invalid.select("event_id"), "event_id", "left_anti")
key = (F.when(F.col("entity") == "customers", F.get_json_object("record_json", "$.customer_id"))
    .when(F.col("entity") == "orders", F.get_json_object("record_json", "$.order_id"))
    .when(F.col("entity") == "payments", F.concat_ws(":",
        F.get_json_object("record_json", "$.order_id"),
        F.get_json_object("record_json", "$.payment_sequential")))
    .when(F.col("entity") == "reviews", F.concat_ws(":",
        F.get_json_object("record_json", "$.review_id"),
        F.get_json_object("record_json", "$.order_id")))
    .when(F.col("entity") == "leads", F.get_json_object("record_json", "$.lead_id"))
    .when(F.col("entity") == "opportunities", F.get_json_object("record_json", "$.opportunity_id"))
    .otherwise(F.col("message_key")))
valid = valid.withColumn("business_key", key)
window = Window.partitionBy("entity", "business_key").orderBy(
    F.col("source_timestamp_ms").desc_nulls_last(), F.col("offset").desc()
)
current = valid.withColumn("row_number", F.row_number().over(window)).filter("row_number = 1 AND op <> 'd'")

entities = ["customers", "orders", "payments", "reviews", "leads", "opportunities"]
counts = {}
for name in entities:
    table = (current.filter(F.col("entity") == name)
        .select("business_key", "record_json", "op", "source_timestamp_ms", "ingested_at", "event_id"))
    table.write.format("delta").mode("overwrite").option("overwriteSchema", "true").save(
        f"s3a://lakehouse/silver/{name}"
    )
    counts[name] = table.count()

print("SMARTCRM_SILVER_COUNTS=" + ",".join(f"{k}:{v}" for k, v in counts.items()))
print(f"SMARTCRM_QUARANTINE_COUNT={invalid.count()}")
spark.stop()
