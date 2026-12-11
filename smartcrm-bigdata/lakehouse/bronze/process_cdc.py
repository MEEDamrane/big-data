#!/usr/bin/env python3
"""Consume Debezium topics and persist the immutable CDC envelope in Delta Bronze."""
from pyspark.sql import SparkSession, functions as F

spark=SparkSession.builder.appName("smartcrm-bronze-cdc").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")
topics="smartcrm.crm.customers,smartcrm.crm.orders,smartcrm.crm.payments,smartcrm.crm.reviews,smartcrm.crm.leads,smartcrm.crm.opportunities"
source=(spark.readStream.format("kafka").option("kafka.bootstrap.servers","kafka:29092").option("subscribe",topics).option("startingOffsets","earliest").option("failOnDataLoss","false").load())
bronze=(source.select(F.col("key").cast("string").alias("message_key"),F.col("value").cast("string").alias("payload_raw"),"topic","partition","offset",F.col("timestamp").alias("kafka_timestamp"),F.current_timestamp().alias("ingested_at"))
    .withColumn("event_id",F.sha2(F.concat_ws(":","topic",F.col("partition"),F.col("offset")),256))
    .withColumn("cdc_operation",F.get_json_object("payload_raw","$.payload.op"))
    .withColumn("source_timestamp_ms",F.get_json_object("payload_raw","$.payload.source.ts_ms").cast("long")))
query=(bronze.writeStream.format("delta").outputMode("append").option("checkpointLocation","s3a://checkpoints/bronze/cdc").trigger(availableNow=True).start("s3a://lakehouse/bronze/cdc_events"))
query.awaitTermination()
count=spark.read.format("delta").load("s3a://lakehouse/bronze/cdc_events").count()
print(f"SMARTCRM_BRONZE_COUNT={count}")
spark.stop()
