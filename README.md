<img width="1906" height="790" alt="Screenshot (1829)" src="https://github.com/user-attachments/assets/2a202e1d-ee17-440b-97f0-31dc1c1dec21" />


## Live Interactive Dashboard
[View the FEFO Inventory Optimization Dashboard on Looker Studio](https://datastudio.google.com/reporting/0ffe93d0-7880-4514-807a-e81e189a3f3c)
# Medical Mission Patient Demand Forecasting & FEFO Pharmaceutical Logistics

An end-to-end **Healthcare & Pharmaceutical Supply Chain Analytics Engineering pipeline** (`Python → DuckDB → dbt → Looker Studio`) designed to replace flat headcount stock guesses with **service-mix SKU demand forecasting** and **First-Expired, First-Out (FEFO)** batch allocation.

## 1. Operational Context & Calibration
While volunteering at large-scale community medical missions (MCGI Cares), post-event service metrics (medical consultations, dental extractions, CBG/ECG diagnostics, and prescriptions dispensed) are transparently tracked, yet pre-deployment pharmacy stock is often estimated using rough pre-registered headcount.

To protect patient privacy while modeling authentic field constraints, this pipeline runs on a synthetic dataset calibrated to **12 real published outreach reports** across four deployment formats:
* **Mega-Missions** *(e.g., Dasmariñas Cavite, Ilagan Arena, Marikina Charity Center — 230 to 500+ clinical consults)*
* **Multi-Barangay Rolling Campaigns** *(e.g., Agno, Pangasinan — 17-site regional replenishment)*
* **Multi-Day Mobile Clinics** *(e.g., Pasig City 3-Day Mobile Outreach — compact van stock rotation)*
* **Remote Municipal Outreaches** *(e.g., Maconacon, Isabela; Limay, Bataan — ~15% pediatric ratio)*

## 2. Architecture & Tech Stack
* **Data Simulation (`Python / Pandas / NumPy`):** Generates 36 mission deployments (including 25% walk-in demand surges), 120 warehouse batches across 8 primary-care SKUs with staggered expiration dates, and SKU-level dispense logs.
* **Data Warehouse (`DuckDB`):** Local analytical engine storing raw, staging, and mart layers.
* **Transformation & Data Quality (`dbt-core`):**
  * **Staging (`stg_missions`, `stg_batches`, `stg_dispenses`):** Type casting, shelf-life calculation, and headcount variance tracking.
  * **Star Schema & Marts (`fct_dispenses`, `mart_fefo_picklist`, `mart_demand_forecast`):**
    * **FEFO Picklist:** Uses SQL window functions (`ROW_NUMBER()` and running cumulative `SUM() OVER (...)` partitioned by `drug_sku` and ordered by `expiration_date ASC`) to rank oldest-expiring safe batches first and flag stock expiring within `< 60 days`.
    * **Service-Mix Demand Model:** Compares flat headcount guesses against a rolling 4-mission service-driver forecast (+15% safety stock buffer) tied to dental extractions, CBG screenings, and adult/pediatric consult ratios.
  * **Automated Testing (`schema.yml`):** Enforces `unique`, `not_null`, and `relationships` referential integrity checks across all primary and foreign keys.
* **BI & Visualization (`Looker Studio`):** Executive replenishment dashboard tracking FEFO pack lists, near-expiry alerts, and walk-in surge variance.

## 3. Repository Structure
```text
├── generate_synthetic_data.py   # Calibrated mission, batch, & dispense generator
├── raw_data/                    # Generated raw source CSVs
├── pharmacy_dbt/                # dbt models (staging + marts) & schema tests
└── exports/                     # Clean mart CSVs ready for Looker Studio
```
