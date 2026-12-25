# HarvestIQ - Task 4: Quantity Standardisation and Privacy

## 1. Objective

Standardise transaction quantities into quintals (Qtl), create consistent
anonymous farmer identifiers, and produce a clean dataset without personal
information.

The original transaction data must remain unchanged.

## 2. Folder Structure

Task4_Quantity_Privacy/
|
|-- task4_quantity_privacy.py
|-- task4_validation.py
|-- Task4_Quantity_Privacy_Design.md
|-- README.md
|
|-- outputs/
    |-- task4_validation_summary.csv

## 3. Quantity Standardisation

The standard reporting unit is Qtl (quintal).

Conversion rules:

| Crop | Original unit | Conversion to Qtl |
|---|---|---|
| Paddy | Bags | Quantity x 0.375 |
| Wheat | Bags | Quantity x 0.5 |
| Any crop | Qtl | Quantity unchanged |

Business assumptions:
- One paddy bag = 37.5 kg.
- One wheat bag = 50 kg (confirmed by the client).
- One Qtl = 100 kg.

Crop classification:
- Paddy: Dhan, Jhona, PADDY.
- Wheat: Kanak, WHEAT.

## 4. Farmer Anonymisation

- PARTY_CODE is used as the source farmer identifier, subject to the
  assumptions recorded in the project decision log.
- Anonymous IDs follow the format F001, F002, and so on.
- Existing mappings are preserved.
- New source codes receive new IDs without replacing existing mappings.
- Missing PARTY_CODE values remain missing.
- Names, mobile numbers and village details are not used to infer
  missing identifiers.

The farmer_code_mapping table contains original source identifiers.
It must remain in the restricted local database and must never be
exported or committed to GitHub.

## 5. Privacy Controls

The clean_transactions table excludes:
- PARTY_CODE
- PARTY_NAME
- MOBILE
- VILLAGE

The clean dataset retains the anonymous farmer_id instead.

Do not commit raw source files, the DuckDB database, or the farmer
mapping table to the repository.

## 6. Processing

Run from the repository root with the project virtual environment active:

    python Task4_Quantity_Privacy/task4_quantity_privacy.py

This creates or refreshes clean_transactions and preserves existing
farmer mappings.

## 7. Independent Validation

Run:

    python Task4_Quantity_Privacy/task4_validation.py

The validation script checks:
- Raw and clean record reconciliation.
- Quantity completeness and positivity.
- Conversion accuracy against original transactions.
- Standard unit consistency.
- Restricted personal-information columns.
- Farmer mapping uniqueness.
- Farmer identifier accounting.
- Crop classification.
- Original source-file SHA-256 checksums.

The aggregate result is saved to:

    Task4_Quantity_Privacy/outputs/task4_validation_summary.csv

## 8. Validation Results

Latest completed validation:

- Total source records: 1,265
- Total clean records: 1,265
- Paddy records: 743
- Wheat records: 522
- Farmer mappings: 378
- Records with anonymous farmer IDs: 1,215
- Records with missing farmer IDs: 50
- Valid standardised quantities: 1,265
- Total standardised quantity: 161,783.75 Qtl
- Original monthly files unchanged: 12 of 12
- Independent validation checks passed: 11 of 11

## 9. Important Restrictions

- Never modify original monthly CSV files.
- Never publish original farmer identifiers or personal information.
- Never commit the local DuckDB database or mapping table.
- Keep unresolved business assumptions documented in the project
  decision log.
- Run validation after processing changes.

