SELECT
    d.dispense_id,
    d.mission_id,
    m.mission_date,
    m.location,
    m.deployment_type,
    d.batch_id,
    b.drug_sku,
    b.drug_name,
    b.category,
    b.expiration_date,
    DATEDIFF('day', m.mission_date, b.expiration_date) AS days_to_expiry_at_dispense,
    d.qty_dispensed,
    d.stockout_shortfall_units
FROM {{ ref('stg_dispenses') }} d
JOIN {{ ref('stg_missions') }} m ON d.mission_id = m.mission_id
JOIN {{ ref('stg_batches') }} b ON d.batch_id = b.batch_id
