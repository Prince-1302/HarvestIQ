# Task 3 — Column-wise Validation Report

## Objective

Validate all twelve monthly transaction files while preserving
the original records and their source-row traceability.

## Input Data

- Monthly files: 12
- Total transaction rows: 1,265
- Transaction columns validated: 18
- Source period: December 2025 to November 2026

## Validation Rules

The validation script checks:

- Required fields
- Transaction number format
- Transaction date and source month consistency
- Transaction type
- Party code format
- Mobile number format
- Crop variety
- Quantity, rate and amount
- Unit consistency
- Payment date
- Moisture and commission values
- Exact duplicate candidates
- Potential test records

## Validation Results

| Metric | Result |
|---|---:|
| Total column checks | 216 |
| Passed checks | 125 |
| Warning checks | 83 |
| Failed checks | 8 |
| PARTY_CODE issue rows | 50 |
| Duplicate candidate rows | 88 |
| Potential test candidate rows | 10 |

## Important Findings

- All failed column checks were related to PARTY_CODE.
- Optional missing values were reported separately as warnings.
- Duplicate candidate rows include original and repeated copies.
- Potential test records require manual review.
- No original transaction rows were deleted or modified by the
  validation script.

## Generated Outputs

- column_validation_report.csv
- validation_issues.csv
- duplicate_rows.csv
- test_rows.csv

## Optional Missing Values

| Column | Missing rows |
|---|---:|
| COMMISSION | 494 |
| MOBILE | 445 |
| REMARKS | 445 |
| MARKET | 337 |
| VILLAGE | 290 |
| MOISTURE | 187 |
| PAY_DATE | 96 |

## Duplicate Investigation

- Exact duplicate groups: 40
- Rows belonging to duplicate groups: 88
- Additional duplicate copies: 48
- No duplicate candidates were automatically deleted.

## Exceptions and Next Steps

- 50 PARTY_CODE issue rows require review.
- 48 additional duplicate copies require confirmation before exclusion.
- 10 potential test/demo rows require manual verification.
- Optional missing values remain documented as warnings.
- No automatic correction or deletion was performed.


## Execution

CSV validation:

```bash
python pipeline/validate_columns.py --csv-dir data/raw