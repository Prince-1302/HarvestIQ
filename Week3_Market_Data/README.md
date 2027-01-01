# HarvestIQ - Week 3 Market Data

## 1. Objective

Collect, validate and document public agricultural market data for Wheat, Paddy (Common) and Paddy (Basmati), focusing on Khanna APMC, Punjab.

The required data includes:
- Daily minimum, maximum and modal prices.
- Daily arrivals quantity (Metric Tonnes).
- Market and variety details.
- Historical coverage for December 2025 to November 2026.

## 2. Primary Data Source

Source: data.gov.in
Resource: Variety-wise Daily Market Prices Data of Commodity

The three original CSV downloads are stored in:

`data/raw/`

Original files have been preserved without modifying their contents. Their SHA-256 checksums are recorded in:

`documentation/source_checksums.txt`

The downloaded CSVs contain:
- Arrival date
- Commodity and commodity code
- District and state
- Market
- Variety and grade
- Minimum, maximum and modal prices

They do not contain arrivals quantity.

## 3. Initial Download Findings

| Commodity | Records | Date Coverage | Khanna APMC Records |
|---|---:|---|---:|
| Paddy (Common) | 392 | 01 Oct 2026 - 26 Nov 2026 | 0 |
| Wheat | 196 | 11 Apr 2026 - 31 Jul 2026 | 0 |
| Paddy (Basmati) | 16 | 02 Dec 2025 - 08 Jan 2026 | 16 |
| **Total** | **604** | | **16** |

### Verified Khanna Basmati observations

The 16 Basmati records were independently inspected in the original CSV.

| Attribute | Finding |
|---|---|
| Commodity | Paddy (Basmati) |
| Variety | 1121 |
| Market | Khanna APMC |
| District | Ludhiana |
| State | Punjab |
| Records | 16 |
| Unique dates | 16 |
| Duplicate dates | 0 |
| Minimum modal price | 2,850 |
| Maximum modal price | 3,900 |
| Average modal price | 3,562.50 |
| Median modal price | 3,650 |

The price statistics are calculated from the 16 modal price observations. They describe only the available observations, not the entire season.

## 4. Data Limitations

1. The downloaded CSV files contain price fields but do not contain arrivals quantity.
2. No Khanna APMC records were found in the downloaded Common Paddy and Wheat extracts.
3. The available date coverage is incomplete for the required December 2025 - November 2026 period.
4. The Basmati extract contains only 16 Khanna APMC observations.
5. Missing dates must remain missing; prices must not be invented or interpolated.
6. These findings describe the downloaded extracts only and do not establish that data is unavailable from every other source.

## 5. AGMARKNET Investigation

The official AGMARKNET portal was investigated for historical price and arrivals data.

The Date Wise Prices for Specified Commodity report was tested for:
- December 2025, Punjab, Wheat.
- December 2025, Punjab, Basmati.

Khanna APMC was not found in either tested report.

The latest Market Wise Price & Arrival report was also tested, but no data was returned for the selected Wheat filters.

Further historical investigation is required.

## 6. CEDA Agmarknet API Investigation

API documentation:

https://api.ceda.ashoka.edu.in/documentation/

### 6.1 Authentication and reference data

- Initial unauthenticated request returned HTTP 401.
- API key was subsequently obtained.
- Bearer token authentication was successfully tested.
- The API key is stored in a temporary PowerShell environment variable named `CEDA_API_KEY`.
- Commodity and geography reference endpoints returned successfully.

Identified commodity IDs:

| Commodity | CEDA Commodity ID |
|---|---:|
| Wheat | 1 |
| Paddy (Common) | 2 |
| Paddy (Basmati) | 414 |

Identified geography IDs:

| Geography | ID |
|---|---:|
| Punjab | 3 |
| Ludhiana district | 41 |

The markets endpoint returned 24 market entries for Ludhiana district. The identified market IDs include:

- Khanna: 237
- Samrala: 639
- Doraha: 1595

Khanna market ID 237 was returned for all three tested commodities.

### 6.2 API prices endpoint tests

The prices endpoint was tested using the following combinations.

**Test A: Swagger example**

- Wheat commodity ID: 1
- State ID: 8
- District ID: 104
- Market IDs: 255 and 3149
- Period: 01 March 2025 - 01 June 2025
- Result: HTTP 200, 168 records.

This confirmed that the authenticated prices endpoint can return records.

**Test B: Wheat across Ludhiana markets**

- Commodity: Wheat
- State ID: 3
- District ID: 41
- All 24 identified Ludhiana market IDs
- Period: 01 March 2025 - 01 June 2025
- Result: HTTP 200, 188 records across 14 markets.
- Khanna records: 0.

**Test C: Common Paddy across Ludhiana markets**

- Commodity ID: 2
- Period: 01 March 2025 - 01 June 2025
- Result: HTTP 200, 0 records.

**Test D: Basmati Paddy across Ludhiana markets**

- Commodity ID: 414
- Period: 01 March 2025 - 01 June 2025
- Result: HTTP 200, 1 record.
- Khanna records: 0.

**Test E: HarvestIQ project-period coverage**

| Commodity | Tested Period | Records |
|---|---|---:|
| Wheat | 11 Apr 2026 - 31 Jul 2026 | 0 |
| Common Paddy | 01 Oct 2026 - 26 Nov 2026 | 0 |
| Basmati Paddy | 02 Dec 2025 - 08 Jan 2026 | 0 |

All three requests returned HTTP 200 with the message "No data exists".

**Test F: Basmati without district filter**

- Commodity ID: 414
- State ID: 3
- Market ID: 237 (Khanna)
- Period: 02 December 2025 - 08 January 2026
- District filter omitted.
- Result: HTTP 200, 0 records.

### 6.3 CEDA and data.gov.in discrepancy

The original data.gov.in Basmati CSV contains 16 verified Khanna APMC observations for 02 December 2025 - 08 January 2026.

The CEDA API returned zero records for the same commodity, market and date period, including when the district filter was omitted.

This is recorded as a source coverage discrepancy.

The zero-record API response must not be interpreted as proof that no market prices existed. The 16 original data.gov.in observations have been retained.

### 6.4 CEDA investigation status
- Quantities endpoint: Successfully tested.
- Quantities coverage for all three commodities during the tested project periods: 0 records returned.
- Khanna arrivals coverage through CEDA: Not established.

- API authentication: Successful.
- Commodity reference data: Retrieved.
- Geography reference data: Retrieved.
- Market reference data: Retrieved.
- Prices endpoint: Successfully tested.
- Khanna historical coverage: Not established through CEDA.
- Quantities endpoint: Not yet tested.
- Full project-period market coverage: Incomplete.

API responses from the tests are stored in the `outputs/` directory.

**Security:** Never commit API keys, credentials or tokens to GitHub.

## 7. Folder Structure

- `data/raw/` - Original downloaded CSV files.
- `data/processed/` - Future cleaned and standardised datasets.
- `scripts/` - Python scripts for API access and data processing.
- `documentation/` - Source notes, checksums and methodology.
- `outputs/` - API responses and analysis outputs.

## 8. Next Steps

1. Investigate the CEDA and data.gov.in Basmati coverage discrepancy.
2. Test the CEDA quantities endpoint for arrivals data.
3. Continue searching for historical Khanna Wheat and Common Paddy prices.
4. Identify additional reliable sources where required.
5. Record missing dates and unavailable market records.
6. Preserve original downloads and raw API responses.
7. Document source limitations, units and extraction details.
8. Prepare validated data for the HarvestIQ market analytics stage.

## 9. Current Status

Initial public data downloads, source-integrity checks and CEDA API authentication are completed.

The CEDA prices endpoint has been tested successfully, but it has not returned records for the required HarvestIQ project-period commodity and market combinations.

Sixteen Khanna Basmati observations from the original data.gov.in extract have been independently verified and basic price statistics calculated.

Historical Wheat and Common Paddy coverage for Khanna, arrivals quantity data and complete December 2025 - November 2026 coverage remain outstanding.

The next investigation will focus on arrivals data and alternative historical market data sources.

## 7. Final Processing Results

### 7.1 Downloaded Data

Three original CSV files were downloaded directly from the data.gov.in website using the Variety-wise Daily Market Prices dataset.

| Commodity | Records | Earliest Date | Latest Date | Khanna Records |
|---|---:|---|---|---:|
| Wheat | 196 | 11 Apr 2026 | 31 Jul 2026 | 0 |
| Paddy (Common) | 392 | 01 Oct 2026 | 26 Nov 2026 | 0 |
| Paddy (Basmati) | 16 | 02 Dec 2025 | 08 Jan 2026 | 16 |
| Total | 604 | | | 16 |

### 7.2 Processing Outputs

The Python processing script is:

`scripts/prepare_market_data.py`

Generated files:

- `outputs/market_data_coverage_summary.csv`
- `outputs/khanna_market_prices.csv`
- `outputs/ludhiana_reference_prices.csv`
- `outputs/data_quality_report.csv`
- `data/processed/all_ludhiana_market_prices.csv`

Processing results:
- Total records processed: 604
- Khanna APMC records: 16
- Other Ludhiana market records: 588
- Missing arrival dates: 0
- Missing market names: 0
- Missing minimum, maximum and modal prices: 0
- Arrival quantity column: Not available

### 7.3 Source Limitations

The downloaded data contains arrival dates and price observations but does not contain arrival quantities.

The downloaded files do not establish complete coverage from December 2025 through November 2026.

Wheat and Paddy (Common) records are from other Ludhiana district markets. The 16 Paddy (Basmati) records are from Khanna APMC.

CEDA API price and quantity investigations were conducted separately. The tested Khanna price queries and quantity queries did not return the required records.

Other investigated sources included the official AGMARKNET portal, its Python SDK and the e-NAM dashboard. A complete Khanna-specific dataset covering all three commodities and the required period could not be established.

Missing market data and arrival quantities have not been estimated or fabricated.

### 7.4 Data Integrity

Original downloaded CSV files were preserved unchanged. Their SHA-256 checksums are recorded in `documentation/source_checksums.txt` and were verified after processing.

### 7.5 Final Status

Week 3 Task 1 source investigation, data acquisition and processing have been completed using available data.

The full requirement for twelve months of Khanna-specific daily prices and arrival quantities remains unmet because the investigated sources did not provide sufficient records.
