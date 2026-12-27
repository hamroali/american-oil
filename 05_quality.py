# Databricks notebook source
from datetime import datetime, date, timezone

checks = []   # har bir tekshiruv natijasi shu yerga yig'iladi

def check(nom, shart, tafsilot):
    holat = "PASS" if shart else "FAIL"
    checks.append((datetime.now(timezone.utc), nom, holat, str(tafsilot)))
    print(f"[{holat}] {nom}: {tafsilot}")

def son(sql):
    return spark.sql(sql).collect()[0][0]

# 1. Yangilik: eng oxirgi sana 7 kundan eski emasmi
oxirgi = son("SELECT MAX(period) FROM eia.silver.spot_prices")
kun_farq = (date.today() - oxirgi).days
check("freshness", kun_farq <= 7, f"oxirgi sana {oxirgi}, {kun_farq} kun oldin")

# 2. Dublikat: Silver'da kalit bo'yicha takror yo'qmi
dup = son("""SELECT COUNT(*) - COUNT(DISTINCT period, series)
             FROM eia.silver.spot_prices""")
check("silver_duplicates", dup == 0, f"{dup} ta dublikat")

# 3. Bo'sh qiymat: kalit va narx ustunlarida NULL yo'qmi
nulls = son("""SELECT COUNT(*) FROM eia.silver.spot_prices
               WHERE period IS NULL OR series IS NULL OR value IS NULL""")
check("silver_nulls", nulls == 0, f"{nulls} ta bo'sh qiymat")

# 4. Diapazon: faqat oxirgi 30 kun (yangi kelgan ma'lumot) tekshiriladi.
#    Neft uchun manfiy narx ham mumkin (2020-04-20 da WTI manfiy bo'lgan), shuning uchun chegara -100.
bad_crude = son("""SELECT COUNT(*) FROM eia.silver.spot_prices
                   WHERE units = '$/BBL' AND (value < -100 OR value >= 300)
                     AND period >= current_date() - INTERVAL 30 DAYS""")
bad_fuel  = son("""SELECT COUNT(*) FROM eia.silver.spot_prices
                   WHERE units = '$/GAL' AND (value <= 0 OR value >= 10)
                     AND period >= current_date() - INTERVAL 30 DAYS""")
check("price_range", bad_crude + bad_fuel == 0,
      f"oxirgi 30 kun: neft {bad_crude}, yoqilg'i {bad_fuel} ta chegaradan tashqari")

# 5. Seriyalar: 7 tasi ham bormi
n_series = son("SELECT COUNT(DISTINCT series) FROM eia.silver.spot_prices")
check("series_count", n_series == 7, f"{n_series} ta seriya")

# 6. Reconciliation: Gold Silver bilan mosmi
s = son("SELECT COUNT(*) FROM eia.silver.spot_prices WHERE series IN ('RWTC','RBRTE')")
g = son("SELECT COUNT(*) FROM eia.gold.crude_daily")
check("gold_crude_reconcile", s == g, f"silver {s} / gold {g}")

s2 = son("SELECT COUNT(*) FROM eia.silver.spot_prices WHERE series NOT IN ('RWTC','RBRTE')")
g2 = son("SELECT COUNT(*) FROM eia.gold.fuel_daily")
check("gold_fuel_reconcile", s2 == g2, f"silver {s2} / gold {g2}")

# --- Natijani logga yozish ---
(spark.createDataFrame(checks, "checked_at timestamp, check_name string, status string, details string")
    .write.mode("append").saveAsTable("eia.ops.quality_log"))

# --- Biror tekshiruv o'tmasa, notebook'ni to'xtatish ---
fail = [c[1] for c in checks if c[2] == "FAIL"]
if fail:
    raise Exception(f"Sifat tekshiruvi o'tmadi: {fail}")
print(f"\nHamma {len(checks)} ta tekshiruv o'tdi ✅")

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT period, crude, price_usd_bbl, ma_30d
# MAGIC FROM eia.gold.crude_daily
# MAGIC ORDER BY period;