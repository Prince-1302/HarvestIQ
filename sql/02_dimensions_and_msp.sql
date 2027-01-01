-- Purpose: Build dimension tables (market, buyer_type, crop_variety) and official fact_msp.

CREATE OR REPLACE TABLE fact_msp AS
SELECT * FROM (VALUES
    ('Paddy (Common)', 'KMS 2025-26', '2025-26', 2369.0, 'PIB/CCEA: MSP for Kharif Crops KMS 2025-26', DATE '2025-05-28', 'https://www.pib.gov.in/PressReleasePage.aspx?PRID=2131983'),
    ('Wheat',          'RMS 2025-26', '2025-26', 2425.0, 'PIB/CCEA: MSP for Rabi Crops RMS 2025-26',   DATE '2024-10-16', 'https://www.pib.gov.in/PressReleasePage.aspx?PRID=2065309'),
    ('Wheat',          'RMS 2026-27', '2026-27', 2585.0, 'PIB/CCEA: MSP for Rabi Crops RMS 2026-27',   DATE '2025-10-01', 'https://www.pib.gov.in/PressReleasePage.aspx?PRID=2173567'),
    ('Paddy (Common)', 'KMS 2026-27', '2026-27', 2441.0, 'PIB/CCEA: MSP for Kharif Crops KMS 2026-27', DATE '2026-05-13', 'https://www.pib.gov.in/PressReleasePage.aspx?PRID=2260618')
) AS t(crop, marketing_season, crop_year, msp_per_qtl, source_title, publication_date, source_url);

CREATE OR REPLACE TABLE dim_market AS
SELECT DISTINCT
    market_clean AS market_key,
    market_clean AS market_name,
    CASE WHEN market_clean IN ('Khanna', 'Samrala') THEN 'Agmarknet Mandis' ELSE 'Direct/Other' END AS market_group
FROM fact_entries;

CREATE OR REPLACE TABLE dim_buyer_type AS
SELECT DISTINCT
    buyer_type AS buyer_type_key,
    buyer_type AS buyer_type_label
FROM fact_entries;

CREATE OR REPLACE TABLE dim_crop_variety AS
SELECT DISTINCT
    crop_variety_group AS crop_variety_key,
    crop,
    crop_variety_group
FROM fact_entries;