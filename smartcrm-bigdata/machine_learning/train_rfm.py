#!/usr/bin/env python3
"""Train a deterministic RFM K-Means model and persist customer segments in Delta."""
import json
from pyspark.ml.clustering import KMeans
from pyspark.ml.evaluation import ClusteringEvaluator
from pyspark.ml.feature import StandardScaler, VectorAssembler
from pyspark.sql import SparkSession, functions as F

spark = SparkSession.builder.appName("smartcrm-rfm-kmeans").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")
source = spark.read.format("delta").load("s3a://lakehouse/gold/customer360")
rfm = (source
    .filter((F.col("order_count") > 0) & F.col("recency_days").isNotNull())
    .select(
        "customer_id",
        F.greatest(F.col("recency_days").cast("double"), F.lit(0.0)).alias("recency"),
        F.col("order_count").cast("double").alias("frequency"),
        F.col("lifetime_value").cast("double").alias("monetary"),
    ))
assembler = VectorAssembler(inputCols=["recency", "frequency", "monetary"], outputCol="raw_features")
assembled = assembler.transform(rfm)
scaler_model = StandardScaler(inputCol="raw_features", outputCol="features", withMean=True, withStd=True).fit(assembled)
featured = scaler_model.transform(assembled)
k = 4
model = KMeans(k=k, seed=42, maxIter=30, featuresCol="features", predictionCol="segment_id").fit(featured)
predictions = model.transform(featured)
silhouette = ClusteringEvaluator(featuresCol="features", predictionCol="segment_id").evaluate(predictions)
summary = (predictions.groupBy("segment_id").agg(
    F.count("*").alias("customers"),
    F.round(F.avg("recency"), 2).alias("avg_recency"),
    F.round(F.avg("frequency"), 2).alias("avg_frequency"),
    F.round(F.avg("monetary"), 2).alias("avg_monetary"),
))
segments = predictions.select("customer_id", "recency", "frequency", "monetary", "segment_id")
segments.write.format("delta").mode("overwrite").option("overwriteSchema", "true").save("s3a://lakehouse/gold/rfm_segments")
summary.write.format("delta").mode("overwrite").option("overwriteSchema", "true").save("s3a://lakehouse/gold/rfm_segment_summary")
counts = {str(row["segment_id"]): row["customers"] for row in summary.collect()}
metrics = {"algorithm": "Spark ML KMeans", "k": k, "seed": 42, "silhouette": round(silhouette, 6), "customers": segments.count(), "segment_counts": counts}
print("SMARTCRM_RFM_MODEL=" + json.dumps(metrics, sort_keys=True))
spark.stop()
