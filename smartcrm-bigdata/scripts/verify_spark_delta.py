#!/usr/bin/env python3
import json
import os
from pyspark.sql import SparkSession

spark = (
    SparkSession.builder.appName("smartcrm-sprint1-verify")
    .config("spark.hadoop.fs.s3a.access.key", os.getenv("AWS_ACCESS_KEY_ID", "smartcrm_minio"))
    .config("spark.hadoop.fs.s3a.secret.key", os.environ["AWS_SECRET_ACCESS_KEY"])
    .getOrCreate()
)
path = "s3a://lakehouse/sprint1/delta_probe"
source = spark.createDataFrame([(1, "smartcrm"), (2, "delta")], ["id", "value"])
source.write.format("delta").mode("overwrite").save(path)
rows = spark.read.format("delta").load(path).orderBy("id").collect()
assert [(row.id, row.value) for row in rows] == [(1, "smartcrm"), (2, "delta")]
print("SMARTCRM_RESULT=" + json.dumps({"ok": True, "spark_version": spark.version, "delta_rows": len(rows), "minio_path": path}))
spark.stop()

