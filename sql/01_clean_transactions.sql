-- Purpose: Built the clean transaction fact table (fact_entries) from validated staging rows.
-- Grain: One accepted transaction per source_file + source_row_no.

CREATE OR REPLACE TABLE fact_entries AS
SELECT
    ROW_NUMBER() OVER (ORDER BY source_file, source_row_no) AS transaction_key,
    source_file,
    source_row_no,
    CAST(transaction_date AS DATE) AS transaction_date,
    TRIM(UPPER(tx_type)) AS tx_type,
    CASE
        WHEN TRIM(UPPER(buyer_type)) = 'AGENCY' THEN 'Agency'
        WHEN TRIM(UPPER(buyer_type)) = 'PRIVATE' THEN 'Private'
        ELSE 'Unresolved'
    END AS buyer_type,
    TRIM(crop) AS crop,
    TRIM(variety) AS variety,
    CASE
        WHEN UPPER(TRIM(variety)) IN ('HD-3086', 'PBW-826') THEN 'Common wheat'
        ELSE TRIM(variety)
    END AS crop_variety_group,
    TRIM(market) AS market_raw,
    CASE
        WHEN LOWER(TRIM(market)) IN ('khanna', 'khanna mandi') THEN 'Khanna'
        WHEN LOWER(TRIM(market)) IN ('samrala', 'samrala yard') THEN 'Samrala'
        WHEN LOWER(TRIM(market)) = 'direct' THEN 'Direct'
        ELSE TRIM(market)
    END AS market_clean,
    CAST(quantity_raw AS DOUBLE) AS quantity_raw,
    TRIM(unit_raw) AS unit_raw,
    CASE
        WHEN LOWER(TRIM(unit_raw)) IN ('qtl', 'quintal', 'quintals') THEN CAST(quantity_raw AS DOUBLE)
        WHEN LOWER(TRIM(unit_raw)) = 'kg' THEN CAST(quantity_raw AS DOUBLE) / 100.0
        WHEN LOWER(TRIM(unit_raw)) IN ('bag', 'bags') AND LOWER(TRIM(crop)) LIKE '%wheat%'
            THEN (CAST(quantity_raw AS DOUBLE) * 50.0) / 100.0
        WHEN LOWER(TRIM(unit_raw)) IN ('bag', 'bags') AND LOWER(TRIM(crop)) LIKE '%paddy%'
            THEN (CAST(quantity_raw AS DOUBLE) * 37.5) / 100.0
        ELSE NULL
    END AS quantity_qtl,
    TRY_CAST(rate AS DOUBLE) AS rate_per_qtl,
    TRY_CAST(amount AS DOUBLE) AS amount_source,
    TRIM(commission_raw) AS commission_raw,
    TRY_CAST(moisture AS DOUBLE) AS moisture_pct,
    TRIM(moisture) AS moisture_raw,
    CAST(pay_date AS DATE) AS pay_date,
    TRIM(remarks) AS remarks,
    farmer_code
FROM stg_client_rows
WHERE disposition IN ('loaded', 'loaded with correction');