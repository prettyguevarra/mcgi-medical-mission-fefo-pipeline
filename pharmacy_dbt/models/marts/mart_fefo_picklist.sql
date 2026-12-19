WITH batch_usage AS (
    SELECT
        b.batch_id,
        b.drug_sku,
        b.drug_name,
        b.category,
        b.expiration_date,
        b.qty_received_units,
        COALESCE(SUM(d.qty_dispensed), 0) AS total_dispensed_units,
        (b.qty_received_units - COALESCE(SUM(d.qty_dispensed), 0)) AS qty_remaining_units
    FROM {{ ref('stg_batches') }} b
    LEFT JOIN {{ ref('stg_dispenses') }} d ON b.batch_id = d.batch_id
    GROUP BY 1, 2, 3, 4, 5, 6
),
reference_date AS (
    SELECT MAX(mission_date) AS as_of_date FROM {{ ref('stg_missions') }}
)
SELECT
    u.drug_sku,
    u.drug_name,
    u.category,
    u.batch_id,
    u.expiration_date,
    DATEDIFF('day', r.as_of_date, u.expiration_date) AS days_until_expiry,
    u.qty_remaining_units,
    -- FEFO Window Function: Rank batches by earliest expiration date per SKU
    ROW_NUMBER() OVER (
        PARTITION BY u.drug_sku 
        ORDER BY u.expiration_date ASC, u.batch_id ASC
    ) AS fefo_pick_priority,
    -- Running cumulative stock available in FEFO order
    SUM(u.qty_remaining_units) OVER (
        PARTITION BY u.drug_sku 
        ORDER BY u.expiration_date ASC, u.batch_id ASC
    ) AS cumulative_fefo_stock,
    CASE
        WHEN DATEDIFF('day', r.as_of_date, u.expiration_date) <= 0 THEN 'QUARANTINE - EXPIRED'
        WHEN DATEDIFF('day', r.as_of_date, u.expiration_date) <= 60 THEN 'PRIORITY - EXPIRING <60D'
        ELSE 'HEALTHY STOCK'
    END AS expiry_status
FROM batch_usage u
CROSS JOIN reference_date r
WHERE u.qty_remaining_units > 0
