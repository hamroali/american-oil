# U.S. Fuel Price Monitor — End-to-End Databricks, EIA API & Power BI Analytics Platform

A production-style, end-to-end **data engineering and business intelligence** project that automatically pulls U.S. crude oil and fuel spot prices from the **U.S. Energy Information Administration (EIA) API**, orchestrates daily **06:00 AM** pipeline runs on **Databricks**, transforms the data through a **Medallion Architecture** (`Bronze → Silver → Gold`), models it into a **Star Schema**, enforces data quality checks, and feeds an interactive **Power BI** dashboard (**U.S. Fuel Price Monitor**) refreshed daily at **07:00 AM**.

---

## Table of Contents

- [Architecture & Daily Schedule](#architecture--daily-schedule)
- [EIA API Data Ingestion](#eia-api-data-ingestion)
- [Databricks Pipeline (Medallion Architecture)](#databricks-pipeline-medallion-architecture)
- [Dimensional Modeling (Star Schema)](#dimensional-modeling-star-schema)
- [Automated Orchestration & Trigger (Daily 06:00)](#automated-orchestration--trigger-daily-0600)
- [Data Quality Validation](#data-quality-validation)
- [Power BI Dashboard — U.S. Fuel Price Monitor](#power-bi-dashboard--us-fuel-price-monitor)
- [Repository Structure](#repository-structure)
- [Tech Stack](#tech-stack)
- [Setup & How to Run](#setup--how-to-run)
- [Author](#author)

---

## Architecture & Daily Schedule

```text
  [Daily Databricks Trigger — 06:00 AM]
                  │
                  ▼
     U.S. EIA Open Data API
                  │
                  ▼
        01_ingest.py (Extract)
                  │
                  ▼
        02_bronze.py (Bronze — Raw Immutable Layer)
                  │
                  ▼
        03_silver.py (Silver — Cleaned & Standardized Layer)
                  │
                  ▼
        04_gold.py (Gold — Curated Business Metrics & Aggregations)
                  │
                  ▼
        05_quality.py (Automated Data Quality Checks)
                  │
                  ▼
     Star Schema Tables (Databricks Gold / Warehouse)
       ├── Dim_date.py         (Calendar / Date Dimension)
       ├── dim_series.py       (Fuel Series / Location / Units Dimension)
       └── fact_price_daily.py (Daily Spot Prices Fact Table)
                  │
                  ▼
  [Power BI Scheduled Refresh — 07:00 AM]
                  │
                  ▼
     U.S. Fuel Price Monitor (Power BI Desktop / Service)
