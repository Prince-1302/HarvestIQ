-- Purpose: Single source of truth for ALL HarvestIQ analytical measures and flags.
CREATE OR REPLACE VIEW vw_transaction_measures AS
SELECT
    e.transaction_key,
    e.transaction_date,
    e.buyer_type,
    e.crop,
    e.crop_variety_group,
    e.market_clean,
    e.quantity_qtl,
    e.rate_per_qtl,
    e.amount_source,
    e.commission_raw,

    -- Measure 1: Commission deduction (confirmed: 'yes' -> 2.5% of sale value)
    CASE
        WHEN e.buyer_type = 'Agency' AND LOWER(TRIM(e.commission_raw)) = 'yes'
            THEN ROUND(COALESCE(e.amount_source, e.quantity_qtl * e.rate_per_qtl) * 0.025, 2)
        WHEN e.buyer_type = 'Private' AND LOWER(e.crop) LIKE '%basmati%'
            THEN TRY_CAST(REPLACE(e.commission_raw, '%', '') AS DOUBLE)
        ELSE NULL
    END AS commission_deduction,

    -- Measure 2: Moisture limit flag (paddy > 17%, wheat > 12%)
    CASE
        WHEN e.moisture_pct IS NULL THEN 'unknown'
        WHEN LOWER(e.crop) LIKE '%paddy%' AND e.moisture_pct > 17.0 THEN 'above_limit'
        WHEN LOWER(e.crop) LIKE '%wheat%' AND e.moisture_pct > 12.0 THEN 'above_limit'
        ELSE 'within_limit'
    END AS moisture_limit_flag,

    -- Measure 3: Price gap vs official MSP (for agency common paddy/wheat)
    m.msp_per_qtl,
    CASE
        WHEN e.buyer_type = 'Agency' AND m.msp_per_qtl IS NOT NULL AND e.rate_per_qtl IS NOT NULL
            THEN ROUND(e.rate_per_qtl - m.msp_per_qtl, 2)
        ELSE NULL
    END AS price_gap_vs_msp,

    -- Measure 4: Payment delay (proxy in days from sale date to full receipt date)
    CASE
        WHEN e.pay_date IS NOT NULL AND e.transaction_date IS NOT NULL
            THEN DATEDIFF('day', e.transaction_date, e.pay_date)
        ELSE NULL
    END AS payment_delay_days,

    -- Measure 5: Lifting delay flag (exact label 'lifting delay' from remarks; no invented threshold)
    CASE
        WHEN LOWER(COALESCE(e.remarks, '')) LIKE '%lifting delay%' THEN 'lifting delay'
        ELSE NULL
    END AS lifting_delay_flag

FROM fact_entries e
LEFT JOIN fact_msp m
    ON (
        (e.crop_variety_group = 'Common wheat' AND m.crop = 'Wheat')
        OR (LOWER(e.crop) LIKE '%paddy%' AND LOWER(e.crop) NOT LIKE '%basmati%' AND m.crop = 'Paddy (Common)')
    )
    AND (
        (m.marketing_season = 'RMS 2026-27' AND e.transaction_date >= DATE '2026-04-01')
        OR (m.marketing_season = 'RMS 2025-26' AND e.transaction_date < DATE '2026-04-01')
        OR (m.marketing_season = 'KMS 2026-27' AND e.transaction_date >= DATE '2026-10-01')
        OR (m.marketing_season = 'KMS 2025-26' AND e.transaction_date < DATE '2026-10-01')
    );