# Databricks notebook source
from pyspark.sql import functions as F
from pyspark.sql.window import Window

b = spark.read.table("eia.bronze.spot_prices")

# Tozalash: nomlar, turlar, bo'sh qatorlar
clean = (b
    .select(
        F.to_date("period").alias("period"),
        F.col("series"),
        F.col("`series-description`").alias("series_name"),
        F.col("product"),
        F.col("`product-name`").alias("product_name"),
        F.col("`area-name`").alias("area_name"),
        F.col("units"),
        F.col("value").cast("double").alias("value"),
        F.col("fetched_at"),
        F.col("source_file"),
    )
)

# Bitta (sana, seriya) uchun faqat eng oxirgi olingan qatorni qoldiramiz
w = Window.partitionBy("period", "series").orderBy(F.col("fetched_at").desc())
latest = (clean
    .withColumn("rn", F.row_number().over(w))
    .filter("rn = 1")
    .drop("rn", "fetched_at")
)

latest.createOrReplaceTempView("spot_updates")
print("Bronze:", b.count(), "| MERGE uchun tayyor:", latest.count())

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE TABLE IF NOT EXISTS eia.silver.spot_prices (
# MAGIC   period DATE, series STRING, series_name STRING, product STRING,
# MAGIC   product_name STRING, area_name STRING, units STRING, value DOUBLE,
# MAGIC   source_file STRING, updated_at TIMESTAMP
# MAGIC );
# MAGIC
# MAGIC MERGE INTO eia.silver.spot_prices AS t
# MAGIC USING spot_updates AS s
# MAGIC ON t.period = s.period AND t.series = s.series
# MAGIC WHEN MATCHED AND t.value <> s.value THEN UPDATE SET
# MAGIC   t.value = s.value, t.source_file = s.source_file, t.updated_at = current_timestamp()
# MAGIC WHEN NOT MATCHED THEN INSERT
# MAGIC   (period, series, series_name, product, product_name, area_name, units, value, source_file, updated_at)
# MAGIC VALUES
# MAGIC   (s.period, s.series, s.series_name, s.product, s.product_name, s.area_name, s.units, s.value, s.source_file, current_timestamp());

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT COUNT(*) AS jami,
# MAGIC        COUNT(DISTINCT period, series) AS noyob_kalitlar
# MAGIC FROM eia.silver.spot_prices;