#!/usr/bin/env python3
import json
from pyspark.sql import SparkSession

spark = SparkSession.builder.appName("smartcrm-persistence-verify").getOrCreate()
path = "s3a://lakehouse/sprint1/delta_probe"
rows = spark.read.format("delta").load(path).count()
if rows != 2:
    raise RuntimeError(f"Expected 2 persisted Delta rows, got {rows}")
print("SMARTCRM_RESULT=" + json.dumps({"ok": True, "delta_rows_after_restart": rows}))
spark.stop()

