WITH mission_sku_actuals AS (
    SELECT
        m.mission_id,
        m.mission_date,
        m.location,
        m.deployment_type,
        m.registered_headcount,
        m.total_medical_consults,
        m.actual_dental_extractions,
        m.actual_cbg_screenings,
        f.drug_sku,
        f.drug_name,
        f.category,
        SUM(f.qty_dispensed + f.stockout_shortfall_units) AS true_demand_units,
        SUM(f.stockout_shortfall_units) AS actual_stockout_units
    FROM {{ ref('stg_missions') }} m
    JOIN {{ ref('fct_dispenses') }} f ON m.mission_id = f.mission_id
    GROUP BY 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11
)
SELECT
    *,
    -- Old Method: Flat pre-registered headcount guess (0.45 units per registered head)
    ROUND(registered_headcount * 0.45, 0) AS old_headcount_estimate_units,
    -- New IE Method: Rolling 4-mission average demand per SKU + 15% safety stock buffer
    ROUND(
        AVG(true_demand_units) OVER (
            PARTITION BY drug_sku, deployment_type 
            ORDER BY mission_date 
            ROWS BETWEEN 4 PRECEDING AND 1 PRECEDING
        ) * 1.15, 0
    ) AS ie_service_mix_forecast_units
FROM mission_sku_actuals
