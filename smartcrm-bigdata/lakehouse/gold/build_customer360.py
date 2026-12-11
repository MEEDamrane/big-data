#!/usr/bin/env python3
"""Create business-ready Gold KPIs and Customer 360 from Silver Delta tables."""
from pyspark.sql import SparkSession, functions as F

spark = SparkSession.builder.appName("smartcrm-gold-customer360").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")

def silver(name):
    return spark.read.format("delta").load(f"s3a://lakehouse/silver/{name}")

customers = (silver("customers")
    .select(
        F.get_json_object("record_json", "$.customer_id").alias("customer_id"),
        F.get_json_object("record_json", "$.customer_unique_id").alias("customer_unique_id"),
        F.get_json_object("record_json", "$.city").alias("city"),
        F.get_json_object("record_json", "$.state").alias("state"),
        F.get_json_object("record_json", "$.origin").alias("origin"),
    ))
orders = (silver("orders")
    .select(
        F.get_json_object("record_json", "$.order_id").alias("order_id"),
        F.get_json_object("record_json", "$.customer_id").alias("customer_id"),
        F.get_json_object("record_json", "$.status").alias("status"),
        F.to_timestamp(F.get_json_object("record_json", "$.purchased_at")).alias("purchased_at"),
    ))
payments = (silver("payments")
    .select(
        F.get_json_object("record_json", "$.order_id").alias("order_id"),
        F.get_json_object("record_json", "$.payment_value").cast("double").alias("payment_value"),
    ))
reviews = (silver("reviews")
    .select(
        F.get_json_object("record_json", "$.order_id").alias("order_id"),
        F.get_json_object("record_json", "$.score").cast("double").alias("review_score"),
    ))

order_facts = (orders
    .join(payments.groupBy("order_id").agg(F.sum("payment_value").alias("revenue")), "order_id", "left")
    .join(reviews.groupBy("order_id").agg(F.avg("review_score").alias("review_score")), "order_id", "left"))
metrics = (order_facts.groupBy("customer_id").agg(
    F.countDistinct("order_id").alias("order_count"),
    F.round(F.sum(F.coalesce("revenue", F.lit(0.0))), 2).alias("lifetime_value"),
    F.max("purchased_at").alias("last_order_at"),
    F.round(F.avg("review_score"), 2).alias("average_review_score"),
))
customer360 = (customers.join(metrics, "customer_id", "left")
    .fillna({"order_count": 0, "lifetime_value": 0.0})
    .withColumn("recency_days", F.datediff(F.current_date(), F.to_date("last_order_at"))))

customer360.write.format("delta").mode("overwrite").option("overwriteSchema", "true").save(
    "s3a://lakehouse/gold/customer360"
)
daily = (order_facts.groupBy(F.to_date("purchased_at").alias("order_date"), "status")
    .agg(F.countDistinct("order_id").alias("orders"), F.round(F.sum("revenue"), 2).alias("revenue")))
daily.write.format("delta").mode("overwrite").option("overwriteSchema", "true").save(
    "s3a://lakehouse/gold/daily_sales"
)
print(f"SMARTCRM_GOLD_CUSTOMER360_COUNT={customer360.count()}")
print(f"SMARTCRM_GOLD_DAILY_SALES_COUNT={daily.count()}")
spark.stop()
