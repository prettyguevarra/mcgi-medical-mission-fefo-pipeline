SELECT
    mission_id,
    CAST(mission_date AS DATE) AS mission_date,
    location,
    deployment_type,
    CAST(registered_headcount AS INTEGER) AS registered_headcount,
    CAST(actual_medical_adult AS INTEGER) AS actual_medical_adult,
    CAST(actual_medical_pedia AS INTEGER) AS actual_medical_pedia,
    (CAST(actual_medical_adult AS INTEGER) + CAST(actual_medical_pedia AS INTEGER)) AS total_medical_consults,
    CAST(actual_dental_extractions AS INTEGER) AS actual_dental_extractions,
    CAST(actual_cbg_screenings AS INTEGER) AS actual_cbg_screenings,
    ROUND(
        ((CAST(actual_medical_adult AS DOUBLE) + CAST(actual_medical_pedia AS DOUBLE)) - registered_headcount) 
        / NULLIF(registered_headcount, 0) * 100, 1
    ) AS headcount_variance_pct
FROM read_csv_auto('../raw_data/raw_missions.csv')
