# Databricks notebook source
# MAGIC %sql
# MAGIC CREATE OR REPLACE TABLE eia.gold.crude_daily AS
# MAGIC SELECT
# MAGIC   period,
# MAGIC   CASE series WHEN 'RWTC' THEN 'WTI' WHEN 'RBRTE' THEN 'Brent' END AS crude,
# MAGIC   value AS price_usd_bbl,
# MAGIC
# MAGIC   -- oldingi kundagi narx va kunlik o'zgarish foizi
# MAGIC   LAG(value) OVER (PARTITION BY series ORDER BY period) AS prev_price,
# MAGIC   ROUND(100 * (value - LAG(value) OVER (PARTITION BY series ORDER BY period))
# MAGIC         / LAG(value) OVER (PARTITION BY series ORDER BY period), 2) AS change_pct,
# MAGIC
# MAGIC   -- sirg'aluvchi o'rtachalar: joriy kun va undan oldingi 6 (29) kun
# MAGIC   ROUND(AVG(value) OVER (PARTITION BY series ORDER BY period
# MAGIC         ROWS BETWEEN 6 PRECEDING AND CURRENT ROW), 2)  AS ma_7d,
# MAGIC   ROUND(AVG(value) OVER (PARTITION BY series ORDER BY period
# MAGIC         ROWS BETWEEN 29 PRECEDING AND CURRENT ROW), 2) AS ma_30d
# MAGIC FROM eia.silver.spot_prices
# MAGIC WHERE series IN ('RWTC', 'RBRTE');

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT 'silver' AS joy, series, COUNT(*) AS qatorlar
# MAGIC FROM eia.silver.spot_prices
# MAGIC WHERE series IN ('RWTC', 'RBRTE')
# MAGIC GROUP BY series
# MAGIC UNION ALL
# MAGIC SELECT 'gold', crude, COUNT(*)
# MAGIC FROM eia.gold.crude_daily
# MAGIC GROUP BY crude;
# MAGIC

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE OR REPLACE TABLE eia.gold.fuel_daily AS
# MAGIC SELECT
# MAGIC   period,
# MAGIC   series,
# MAGIC   CASE WHEN product_name ILIKE '%diesel%' THEN 'Diesel' ELSE 'Gasoline' END AS fuel,
# MAGIC   area_name,
# MAGIC   value AS price_usd_gal,
# MAGIC
# MAGIC   -- kunlik o'zgarish
# MAGIC   ROUND(value - LAG(value) OVER (PARTITION BY series ORDER BY period), 3) AS change_usd,
# MAGIC
# MAGIC   -- 30 savdo kunlik sirg'aluvchi o'rtacha
# MAGIC   ROUND(AVG(value) OVER (PARTITION BY series ORDER BY period
# MAGIC         ROWS BETWEEN 29 PRECEDING AND CURRENT ROW), 3) AS ma_30d
# MAGIC FROM eia.silver.spot_prices
# MAGIC WHERE series NOT IN ('RWTC', 'RBRTE');

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE OR REPLACE TABLE eia.gold.crude_vs_diesel AS
# MAGIC SELECT
# MAGIC   c.period,
# MAGIC   c.value                     AS wti_usd_bbl,       -- neft, $/barrel
# MAGIC   d.value                     AS diesel_usd_gal,    -- dizel, $/gallon
# MAGIC   ROUND(d.value * 42, 2)      AS diesel_usd_bbl,    -- dizel, $/barrel ga o'tkazilgan
# MAGIC   ROUND(d.value * 42 - c.value, 2) AS spread_usd_bbl -- dizel minus neft
# MAGIC FROM eia.silver.spot_prices AS c
# MAGIC JOIN eia.silver.spot_prices AS d
# MAGIC   ON c.period = d.period
# MAGIC WHERE c.series = 'RWTC'
# MAGIC   AND d.series = 'EER_EPD2DXL0_PF4_RGC_DPG';
# MAGIC   

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT 'fuel_daily' AS jadval, COUNT(*) AS qatorlar FROM eia.gold.fuel_daily
# MAGIC UNION ALL
# MAGIC SELECT 'crude_vs_diesel', COUNT(*) FROM eia.gold.crude_vs_diesel;
# MAGIC