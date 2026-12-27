# Databricks notebook source
import requests   # API'ga so'rov yuborish uchun

# 1. Sozlamalar
API_KEY = "mpWkLRc6p9BwBtwPHLmw76wkrPQhrjPMgztLKtKp"   # test uchun; keyin secret'ga o'tkazamiz
URL = "https://api.eia.gov/v2/petroleum/pri/spt/data/"   # neft spot narxlari

import requests

URL = "https://api.eia.gov/v2/petroleum/pri/spt/data/"

# Bizga kerakli 7 ta seriya
SERIES = [
    "RWTC",                          # Neft: WTI (Cushing, OK)
    "RBRTE",                         # Neft: Brent (Yevropa)
    "EER_EPD2DXL0_PF4_RGC_DPG",      # Dizel: Gulf Coast ULSD
    "EER_EPD2DXL0_PF4_Y35NY_DPG",    # Dizel: New York Harbor ULSD
    "EER_EPD2DC_PF4_Y05LA_DPG",      # Dizel: Los Angeles CARB
    "EER_EPMRU_PF4_RGC_DPG",         # Benzin: Gulf Coast Regular
    "EER_EPMRU_PF4_Y35NY_DPG",       # Benzin: New York Harbor Regular
]

params = {
    "api_key": API_KEY,
    "frequency": "daily",
    "data[0]": "value",
    "facets[series][]": SERIES,      # faqat shu seriyalarni olish
    "start": "2026-12-01",
    "sort[0][column]": "period",
    "sort[0][direction]": "desc",
    "length": 5000
}

r = requests.get(URL, params=params, timeout=30)
print("Status:", r.status_code)

rows = r.json()["response"]["data"]
print("Kelgan qatorlar:", len(rows))

# Nechta har xil seriya kelganini sanash
kelgan = set(row["series"] for row in rows)
print("Har xil seriyalar:", len(kelgan))

# Qaysi seriya kelmay qolganini tekshirish
yetishmaydi = set(SERIES) - kelgan
print("Kelmagan seriyalar:", yetishmaydi if yetishmaydi else "yo'q, hammasi keldi ✅")

print("-" * 60)
for row in rows[:7]:
    print(row["period"], "|", row["series"], "|", row["value"], row["units"])

# COMMAND ----------

# MAGIC %sql
# MAGIC -- 1. Loyiha uchun alohida catalog
# MAGIC CREATE CATALOG IF NOT EXISTS eia;
# MAGIC
# MAGIC -- 2. Har bir qatlam uchun schema
# MAGIC CREATE SCHEMA IF NOT EXISTS eia.raw;      -- API'dan kelgan xom fayllar
# MAGIC CREATE SCHEMA IF NOT EXISTS eia.bronze;   -- xom jadvallar
# MAGIC CREATE SCHEMA IF NOT EXISTS eia.silver;   -- tozalangan jadvallar
# MAGIC CREATE SCHEMA IF NOT EXISTS eia.gold;     -- dashboard uchun jadvallar
# MAGIC CREATE SCHEMA IF NOT EXISTS eia.ops;      -- loglar va sifat tekshiruvi
# MAGIC
# MAGIC -- 3. Fayllar uchun volume'lar
# MAGIC CREATE VOLUME IF NOT EXISTS eia.raw.landing;      -- JSON fayllar tushadigan joy
# MAGIC CREATE VOLUME IF NOT EXISTS eia.raw.checkpoints;  -- Auto Loader xotirasi

# COMMAND ----------

# MAGIC %sql
# MAGIC SHOW SCHEMAS IN eia;