# Databricks notebook source
import requests, json, os, time
from datetime import datetime, timedelta

# ---------- Sozlamalar ----------
API_KEY = dbutils.secrets.get(scope="eia", key="api_key")
URL = "https://api.eia.gov/v2/petroleum/pri/spt/data/"
SERIES = [
    "RWTC", "RBRTE",
    "EER_EPD2DXL0_PF4_RGC_DPG", "EER_EPD2DXL0_PF4_Y35NY_DPG", "EER_EPD2DC_PF4_Y05LA_DPG",
    "EER_EPMRU_PF4_RGC_DPG", "EER_EPMRU_PF4_Y35NY_DPG",
]
LANDING = "/Volumes/eia/raw/landing/spot"
PAGE = 5000              # EIA bir so'rovda ko'pi bilan 5000 qator beradi
os.makedirs(LANDING, exist_ok=True)

# ---------- 1. Qaysi sanadan boshlab olamiz ----------
bor_fayllar = os.listdir(LANDING)
if len(bor_fayllar) == 0:
    start = "2020-01-01"                                   # birinchi marta: to'liq tarix
else:
    start = (datetime.utcnow() - timedelta(days=14)).strftime("%Y-%m-%d")   # keyingi safar: oxirgi 14 kun
print("Boshlanish sanasi:", start)

# ---------- 2. Qayta urinish bilan so'rov yuborish ----------
def sorov(params, urinish=3):
    for i in range(1, urinish + 1):
        try:
            r = requests.get(URL, params=params, timeout=60)
            if r.status_code == 200:
                return r.json()
            print(f"{i}-urinish: status {r.status_code}")
        except requests.exceptions.RequestException as e:
            print(f"{i}-urinish: {e}")
        time.sleep(5 * i)                                  # har safar biroz ko'proq kutamiz
    raise Exception("API 3 marta javob bermadi, ingest to'xtatildi")

# ---------- 3. Sahifalab hamma qatorlarni olish ----------
hamma = []
offset = 0
while True:
    params = {
        "api_key": API_KEY,
        "frequency": "daily",
        "data[0]": "value",
        "facets[series][]": SERIES,
        "start": start,
        "sort[0][column]": "period",
        "sort[0][direction]": "asc",
        "offset": offset,
        "length": PAGE,
    }
    javob = sorov(params)
    qatorlar = javob["response"]["data"]
    jami = int(javob["response"]["total"])
    hamma.extend(qatorlar)
    print(f"offset={offset}: {len(qatorlar)} qator olindi (jami {jami})")
    offset += PAGE
    if offset >= jami or len(qatorlar) == 0:
        break

# ---------- 4. JSON fayl qilib saqlash ----------
vaqt = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
fayl = f"{LANDING}/spot_{vaqt}.json"
with open(fayl, "w") as f:
    json.dump({
        "fetched_at": datetime.utcnow().isoformat(),
        "start": start,
        "row_count": len(hamma),
        "data": hamma,
    }, f)

print("Saqlandi:", fayl, "| qatorlar:", len(hamma))
assert len(hamma) == jami, "Olingan qatorlar soni EIA'dagi jamiga teng emas!"

# COMMAND ----------

display(dbutils.fs.ls("/Volumes/eia/raw/landing/spot/"))