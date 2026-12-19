SELECT
    dispense_id,
    mission_id,
    batch_id,
    drug_sku,
    CAST(qty_dispensed AS INTEGER) AS qty_dispensed,
    CAST(stockout_shortfall_units AS INTEGER) AS stockout_shortfall_units
FROM read_csv_auto('../raw_data/raw_dispense_logs.csv')
