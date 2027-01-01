# HarvestIQ – Week 3 Agmarknet Data Handover

## What this package contains
- `HarvestIQ_Agmarknet_Processing_Validation_Report.docx` – detailed handover report.
- `README.md` – this quick guide.
- `source_note_template.csv` – source metadata fields to complete from the actual download log.
- `market_data_coverage_summary.csv` – coverage counts visible in the supplied screenshots.
- `khanna_coverage_summary.csv` – Khanna-specific availability summary.
- `validation_summary.csv` – validation results visible in the supplied screenshots.

## Key results
- Broader processed dataset: 604 records.
- Paddy (Common): 392; Wheat: 196; Paddy (Basmati): 16.
- Khanna APMC subset: 16 records, all Paddy (Basmati).
- Khanna available dates: 16.
- Khanna missing dates: 349 within the configured 365-day window (01-Dec-2025 to 30-Nov-2026).
- Displayed checks: 0 duplicate rows, 0 invalid dates, 0 invalid price records, and 0 missing values in the listed checked columns.

## Important interpretation
The 604 records are across the broader market dataset, not Khanna-only records. Only 16 records are confirmed for Khanna APMC. A missing date means no matching record was found in the available dataset; it does not prove that the market was closed or had no trading.

## Source note completion
The screenshots do not provide exact source URLs or download timestamps. Fill `source_note_template.csv` using the original download history. Do not invent or estimate these details.

## Expected project output paths shown in the terminal
- `Week3_Market_Data/data/processed/all_ludhiana_market_prices.csv`
- `Week3_Market_Data/outputs/khanna_market_prices_available.csv`
- `Week3_Market_Data/outputs/khanna_missing_dates.csv`
- `Week3_Market_Data/outputs/khanna_coverage_summary.csv`
- `Week3_Market_Data/outputs/khanna_validation_report.csv`
- `Week3_Market_Data/outputs/market_data_coverage_summary.csv`

Before submission, verify these files exist in the repository and that the final processed CSV's commodity date ranges match the report.
