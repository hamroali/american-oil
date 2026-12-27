# Databricks notebook source
# MAGIC %sql
# MAGIC CREATE OR REPLACE TABLE eia.gold.fact_price_daily AS
# MAGIC SELECT
# MAGIC   CAST(date_format(s.period, 'yyyyMMdd') AS INT) AS date_key,    -- dim_date ga ulanadi
# MAGIC   d.series_key,                                                   -- dim_series ga ulanadi
# MAGIC   s.value                                        AS price
# MAGIC FROM eia.silver.spot_prices AS s
# MAGIC JOIN eia.gold.dim_series     AS d
# MAGIC   ON s.series = d.series_code;
# MAGIC
# MAGIC -- natijani darhol ko'rish
# MAGIC SELECT COUNT(*) AS qatorlar,
# MAGIC        COUNT(DISTINCT date_key, series_key) AS noyob_kalitlar
# MAGIC FROM eia.gold.fact_price_daily;
# MAGIC

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT
# MAGIC   dd.year_month,
# MAGIC   ds.location,
# MAGIC   ROUND(AVG(f.price), 3) AS avg_price_usd_gal
# MAGIC FROM eia.gold.fact_price_daily AS f
# MAGIC JOIN eia.gold.dim_date   AS dd ON f.date_key   = dd.date_key
# MAGIC JOIN eia.gold.dim_series AS ds ON f.series_key = ds.series_key
# MAGIC WHERE ds.fuel = 'Diesel'
# MAGIC   AND dd.year = 2026
# MAGIC GROUP BY dd.year_month, ds.location
# MAGIC ORDER BY dd.year_month, ds.location;