import os
import numpy as np
import pandas as pd

np.random.seed(42)
os.makedirs("raw_data", exist_ok=True)

# 1. Generate 36 Missions Calibrated to Real Outreach Benchmarks
deployment_types = [
    ("Mega_Mission", 220, 480, 140),
    ("Municipal_Outreach", 100, 190, 55),
    ("Mobile_Clinic_3Day", 65, 130, 35),
    ("Rolling_Barangay_Wave", 50, 95, 25),
]
locations = [
    "Dasmarinas_Cavite", "Marikina_City", "Ilagan_Isabela", "Dumaguete_City",
    "Agno_Pangasinan", "Pasig_Mobile", "Limay_Bataan", "Maconacon_Isabela",
    "Cabuyao_Laguna", "Cagayan_de_Oro", "Lupon_Davao", "Angeles_Pampanga"
]

missions = []
base_date = pd.to_datetime("2026-01-10")

for i in range(1, 37):
    dtype, min_c, max_c, avg_dental = deployment_types[i % len(deployment_types)]
    mission_date = base_date + pd.Timedelta(days=i * 10)
    reg_headcount = np.random.randint(min_c, max_c)
    
    # 25% of missions experience walk-in surges (+20% to +40% over registered)
    surge_multiplier = np.random.uniform(1.20, 1.40) if np.random.rand() < 0.25 else np.random.uniform(0.90, 1.05)
    total_med = int(reg_headcount * surge_multiplier)
    pedia_med = int(total_med * np.random.uniform(0.12, 0.18))
    adult_med = total_med - pedia_med
    dental_ext = int(avg_dental * surge_multiplier * np.random.uniform(0.8, 1.2))
    cbg_tests = int(total_med * np.random.uniform(0.20, 0.35))

    missions.append({
        "mission_id": f"MSN-{i:03d}",
        "mission_date": mission_date.strftime("%Y-%m-%d"),
        "location": locations[i % len(locations)],
        "deployment_type": dtype,
        "registered_headcount": reg_headcount,
        "actual_medical_adult": adult_med,
        "actual_medical_pedia": pedia_med,
        "actual_dental_extractions": dental_ext,
        "actual_cbg_screenings": cbg_tests
    })

df_missions = pd.DataFrame(missions)

# 2. Generate 120 Warehouse Batches with Staggered Expiration Dates (FEFO)
skus = [
    ("SKU-01", "Paracetamol 500mg Tab", "Analgesic"),
    ("SKU-02", "Mefenamic Acid 500mg Cap", "Analgesic"),
    ("SKU-03", "Amoxicillin 500mg Cap", "Antibiotic"),
    ("SKU-04", "Losartan 50mg Tab", "Maintenance"),
    ("SKU-05", "Metformin 500mg Tab", "Maintenance"),
    ("SKU-06", "Cetirizine 10mg Tab", "Antihistamine"),
    ("SKU-07", "Paracetamol 250mg/5mL Susp", "Pediatric_Susp"),
    ("SKU-08", "Amoxicillin 250mg/5mL Susp", "Pediatric_Susp"),
]

batches = []
for b in range(1, 121):
    sku_code, drug_name, category = skus[b % len(skus)]
    rec_date = base_date - pd.Timedelta(days=np.random.randint(15, 90))
    # Inject ~10% short-dated batches (30-60 days shelf life)
    shelf_days = np.random.randint(30, 60) if np.random.rand() < 0.12 else np.random.randint(120, 540)
    exp_date = rec_date + pd.Timedelta(days=shelf_days)
    qty_rec = np.random.randint(300, 1200)

    batches.append({
        "batch_id": f"BCH-{b:04d}",
        "drug_sku": sku_code,
        "drug_name": drug_name,
        "category": category,
        "received_date": rec_date.strftime("%Y-%m-%d"),
        "expiration_date": exp_date.strftime("%Y-%m-%d"),
        "qty_received_units": qty_rec
    })

df_batches = pd.DataFrame(batches)

# 3. Simulate FEFO Allocation & Service-Mix Dispense Logs
batch_stock = df_batches.copy()
batch_stock["qty_remaining"] = batch_stock["qty_received_units"]
dispenses = []
disp_counter = 1

for _, m in df_missions.iterrows():
    m_date = m["mission_date"]
    # Service-mix driven demand per SKU
    demand_map = {
        "SKU-01": int(m["actual_medical_adult"] * 0.65),
        "SKU-02": int(m["actual_dental_extractions"] * 0.85),
        "SKU-03": int(m["actual_dental_extractions"] * 0.75 + m["actual_medical_adult"] * 0.15),
        "SKU-04": int(m["actual_cbg_screenings"] * 0.60),
        "SKU-05": int(m["actual_cbg_screenings"] * 0.70),
        "SKU-06": int(m["actual_medical_adult"] * 0.25),
        "SKU-07": int(m["actual_medical_pedia"] * 0.80),
        "SKU-08": int(m["actual_medical_pedia"] * 0.50),
    }

    for sku, needed in demand_map.items():
        # Filter unexpired batches & sort by earliest expiration (FEFO)
        eligible = batch_stock[
            (batch_stock["drug_sku"] == sku) &
            (batch_stock["expiration_date"] > m_date) &
            (batch_stock["qty_remaining"] > 0)
        ].sort_values("expiration_date")

        remaining_need = needed
        for idx, row in eligible.iterrows():
            if remaining_need <= 0:
                break
            take = min(row["qty_remaining"], remaining_need)
            batch_stock.at[idx, "qty_remaining"] -= take
            remaining_need -= take

            dispenses.append({
                "dispense_id": f"DSP-{disp_counter:05d}",
                "mission_id": m["mission_id"],
                "batch_id": row["batch_id"],
                "drug_sku": sku,
                "qty_dispensed": int(take),
                "stockout_shortfall_units": int(remaining_need) if remaining_need > 0 else 0
            })
            disp_counter += 1

df_dispenses = pd.DataFrame(dispenses)
df_missions.to_csv("raw_data/raw_missions.csv", index=False)
df_batches.to_csv("raw_data/raw_inventory_batches.csv", index=False)
df_dispenses.to_csv("raw_data/raw_dispense_logs.csv", index=False)
print("Success! Generated 3 CSVs in raw_data/")
