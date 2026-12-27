# Databricks notebook source
for p in ["/Volumes/eia/raw/checkpoints/_schemas/spot",
          "/Volumes/eia/raw/checkpoints/_checkpoints/bronze_spot"]:
    try:
        dbutils.fs.rm(p, True)
        print("O'chirildi:", p)
    except Exception:
        print("Yo'q edi:", p)

# COMMAND ----------

from pyspark.sql.functions import col, explode, current_timestamp

SRC = "/Volumes/eia/raw/landing/spot"
CP  = "/Volumes/eia/raw/checkpoints"

# 1. Auto Loader: yangi JSON fayllarni o'qish
raw = (spark.readStream
    .format("cloudFiles")
    .option("cloudFiles.format", "json")
    .option("multiLine", "true")                       # bitta fayl = bitta katta JSON obyekt
    .option("cloudFiles.inferColumnTypes", "true")     # data'ni ro'yxat (ARRAY) deb tanishi uchun
    .option("cloudFiles.schemaLocation", f"{CP}/_schemas/spot")
    .load(SRC)
)

# 2. data ro'yxatini qatorlarga yoyish
bronze = (raw
    .select(
        col("fetched_at"),
        col("_metadata.file_path").alias("source_file"),
        explode(col("data")).alias("r")
    )
    .select("r.*", "fetched_at", "source_file")
    .withColumn("ingest_ts", current_timestamp())
)

# 3. Bronze jadvalga yozish
(bronze.writeStream
    .option("checkpointLocation", f"{CP}/_checkpoints/bronze_spot")
    .trigger(availableNow=True)
    .toTable("eia.bronze.spot_prices")
    .awaitTermination()
)
print("Bronze tayyor ✅")

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT source_file, COUNT(*) AS qatorlar
# MAGIC FROM eia.bronze.spot_prices
# MAGIC GROUP BY source_file;