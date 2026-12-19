SELECT
    batch_id,
    drug_sku,
    drug_name,
    category,
    CAST(received_date AS DATE) AS received_date,
    CAST(expiration_date AS DATE) AS expiration_date,
    CAST(qty_received_units AS INTEGER) AS qty_received_units,
    DATEDIFF('day', CAST(received_date AS DATE), CAST(expiration_date AS DATE)) AS initial_shelf_life_days
FROM read_csv_auto('../raw_data/raw_inventory_batches.csv')
