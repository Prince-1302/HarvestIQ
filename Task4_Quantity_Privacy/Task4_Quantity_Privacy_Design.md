# HarvestIQ - Task 4
## Quantity Standardisation and Farmer Data Privacy

Date: 25 December 2026
Status: Implementation completed; final repository checks pending.

### 1. Objective
Convert transaction quantities into Quintals (Qtl), anonymise farmer identifiers, and exclude personal information from clean datasets and outputs.

### 2. Standard Unit
- 1 Qtl = 100 kg
- 1 tonne = 10 Qtl

### 3. Source Quantity Summary

| Source unit | Records |
|---|---:|
| Qtl | 884 |
| Bags | 381 |
| Total | 1265 |

### 4. Conversion Rules

| Crop | Source unit | Conversion |
|---|---|---|
| Paddy | Qtl | QTY unchanged |
| Paddy | Bags | QTY x 0.375 |
| Wheat | Qtl | QTY unchanged |
| Wheat | Bags | QTY x 0.5 |

Paddy bag weight is 37.5 kg (BRD R5).
Wheat bag weight is 50 kg (client confirmation, Decision Log D-01).

### 5. Crop Classification
Paddy varieties: Dhan, Jhona, PADDY, Paddy.
Wheat varieties: Kanak, WHEAT, Wheat.

Bag records:
- Paddy: 230
- Wheat: 151
- Unmapped: 0

### 6. Farmer Anonymisation
The clean dataset uses anonymous farmer identifiers such as F001.

Implementation results:
- Total records: 1265
- Records with farmer codes: 1215
- Records without farmer codes: 50
- Distinct anonymous codes: 378

Missing identifiers remain NULL. No identifiers are inferred from names, mobile numbers, or village details.

Using PARTY_CODE across all transaction types remains a provisional assumption pending client confirmation.

The farmer_code_mapping table contains original identifiers and must remain restricted locally. Preserve this mapping when processing future records.

### 7. Privacy
The clean_transactions table excludes:
- PARTY_CODE
- PARTY_NAME
- MOBILE
- VILLAGE

The original raw_transaction table and source files are retained separately.

Raw data, the local mapping, database files, and confidential client documents must not be committed to GitHub.

### 8. Database Implementation
Two tables were created:
- farmer_code_mapping
- clean_transactions

All clean quantities are stored in qty_qtl, with UNIT set to Qtl.

### 9. Validation Results

| Check | Result |
|---|---:|
| Raw records | 1265 |
| Clean records | 1265 |
| Valid quantities | 1265 |
| Invalid quantities | 0 |
| Clean records in Qtl | 1265 |
| Personal-information columns in clean table | 0 |
| Missing farmer codes | 50 |

Clean crop counts:
- Paddy: 743
- Wheat: 522

Total standardised quantity: 161783.75 Qtl.

### 10. Source File Integrity
All 12 original monthly CSV files passed SHA-256 comparison against the original checksum baseline.
- Unchanged: 12
- Changed: 0
- Missing: 0

### 11. Remaining Submission Checks
- Review Git tracking and ignored files.
- Confirm no personal information is present in logs or committed files.
- Commit only approved scripts and documentation.
