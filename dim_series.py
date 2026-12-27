# Databricks notebook source
# MAGIC %sql
# MAGIC CREATE OR REPLACE TABLE eia.gold.dim_series AS
# MAGIC SELECT
# MAGIC   ROW_NUMBER() OVER (ORDER BY series) AS series_key,
# MAGIC   series                              AS series_code,
# MAGIC   CASE
# MAGIC     WHEN units = '$/BBL'               THEN 'Crude oil'
# MAGIC     WHEN product_name ILIKE '%diesel%' THEN 'Diesel'
# MAGIC     ELSE 'Gasoline'
# MAGIC   END                                 AS fuel,
# MAGIC   CASE
# MAGIC     WHEN series = 'RWTC'           THEN 'Cushing, OK'
# MAGIC     WHEN series = 'RBRTE'          THEN 'Europe (Brent)'
# MAGIC     WHEN series LIKE '%_RGC_%'     THEN 'U.S. Gulf Coast'
# MAGIC     WHEN series LIKE '%_Y35NY_%'   THEN 'New York Harbor'
# MAGIC     WHEN series LIKE '%_Y05LA_%'   THEN 'Los Angeles'
# MAGIC     ELSE area_name
# MAGIC   END                                 AS location,
# MAGIC   CASE
# MAGIC     WHEN series = 'RWTC'  THEN 'WTI'
# MAGIC     WHEN series = 'RBRTE' THEN 'Brent'
# MAGIC     ELSE product_name
# MAGIC   END                                 AS series_label,
# MAGIC   product_name,
# MAGIC   units
# MAGIC FROM (
# MAGIC   SELECT DISTINCT series, product_name, area_name, units
# MAGIC   FROM eia.silver.spot_prices
# MAGIC );

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT * FROM eia.gold.dim_series ORDER BY series_key;