HarvestIQ – Week 2, Task 1

Monthly Transaction Data Loading and Reconciliation Handover

Project: HarvestIQ – Bansal and Sons Commission Agents
Task: Week 2 – Task 1: Load all twelve monthly transaction files and reconcile row counts
Reporting period: December 2025 – November 2026
Status: Technical loading and reconciliation completed
Date: 24 December 2026

1. Task Objective

The objective of Task 1 was to load all twelve monthly transaction CSV files into the HarvestIQ raw data layer while preserving the original source files and ensuring that every source row was accounted for.

The task required us to demonstrate that:

All twelve monthly files were loaded.

The original row count of each file matched the number of rows loaded into the raw database table.

Loaded rows and set-aside rows accounted for every source row, with zero unaccounted rows.

Original source files remained unchanged, verified through SHA-256 checksums.

2. Source Data Overview

Number of monthly CSV files: 12

Reporting period: December 2025 to November 2026

Number of columns in each source file: 18

Total source data rows: 1,265 (excluding headers)

2.1 Source Data Column Structure

The original monthly CSV files contain the following 18 columns:

No.	Column name	Description
1	TXN_NO	    Transaction number
2	TXN_DATE	Transaction date
3	TYPE	    Transaction type
4	PARTY_CODE	Party identifier
5	PARTY_NAME	Party name
6	MOBILE	    Mobile number
7	VILLAGE	    Village
8	VARIETY	    Crop variety
9	GRADE	    Crop grade
10	QTY	        Transaction quantity
11	UNIT	    Quantity unit
12	RATE	    Transaction rate
13	AMOUNT	    Transaction amount
14	MARKET	    Market name
15	PAY_DATE	Payment date
16	REMARKS	    Additional remarks
17	MOISTURE	Moisture percentage
18	COMMISSION	Commission information
	Total	    18 columns

The source CSV headers and original files were retained without modification.

3. Monthly Loading and Reconciliation Results

All twelve monthly files were loaded into the raw_transaction table in DuckDB.

The following table compares the original source row counts with the loaded row counts.

No.	Month	Original rows	Loaded rows	Set aside	Difference
1	Dec 2025	44	44	0	0
2	Jan 2026	22	22	0	0
3	Feb 2026	24	24	0	0
4	Mar 2026	31	31	0	0
5	Apr 2026	271	271	0	0
6	May 2026	189	189	0	0
7	Jun 2026	31	31	0	0
8	Jul 2026	24	24	0	0
9	Aug 2026	29	29	0	0
10	Sep 2026	89	89	0	0
11	Oct 2026	278	278	0	0
12	Nov 2026	233	233	0	0
	Total	1,265	1,265	0	0

Reconciliation result: All twelve monthly files have the status RECONCILED.

The reconciliation condition was:

Original rows = Loaded rows + Set-aside rows

For every monthly file, the difference was zero.

4. Row-Level Accounting

A row-accounting report was generated to maintain traceability of the source records.

The report includes:

source_file: Original monthly CSV filename.

source_row_number: Source row reference.

loading_status: Loading outcome.

loading_note: Loading-related information.

Verified results:

Total row-accounting records: 1,265

Records marked LOADED: 1,265

Records marked SET_ASIDE: 0

Unaccounted records: 0

All 1,265 source rows were accounted for as loaded.

The loading note indicates that validation is pending. This is intentional because column-level validation and data-quality review are separate activities.

5. Database Verification

Database: data/processed/harvestiq.duckdb
Table: raw_transaction

The database was independently queried in read-only mode after loading.

Verification results:

Expected table found: raw_transaction

Total database records: 1,265

Monthly database counts: Matched all twelve source-file counts.

Database total: Matched the total source row count.

6. Original Source File Integrity – SHA-256 Verification

A SHA-256 checksum baseline was maintained for the twelve original monthly CSV files.

The checksum verification script compared the saved baseline against the current source files.

Verification results:

Files checked: 12

Matching checksums: 12

Mismatched checksums: 0

Terminal verification result:

SUCCESS: All original CSV files are unchanged.

This confirms that the original CSV files match their recorded checksum baseline.

7. Scripts Used

Script                                  Purpose

loading_tests_task1/inspect_monthly_files.py          Inspects monthly source files and their structure.

loading_tests_task1/Loading_twelve_monthly_Files.py   Loads the monthly transaction files into DuckDB.

loading_tests_task1/create_loading_report.py          Generates loading reconciliation and row-accounting reports.

loading_tests_task1/check_raw_file_checksums.py       Creates and verifies SHA-256 checksums for source files.

8. Generated Evidence Files

File                                                Purpose

data/processed/loading_reconciliation_by_file.csv   Monthly original-versus-loaded row-count reconciliation.

data/processed/row_accounting.csv                   Row-level loading status and source traceability.

data/processed/raw_checksums_before.csv             SHA-256 baseline for the original monthly files.

data/processed/harvestiq.duckdb                     Local DuckDB database containing the raw transaction table.

The database and source data are retained locally and should not be committed to a public repository.

9. Final Loading Summary

Metric	Verified result
Monthly files received	    12
Columns per source file	    18
Total source rows	        1,265
Total loaded rows	        1,265
Corrected rows during loading	0
Set-aside rows	            0
Unaccounted rows	        0
SHA-256 checksum matches	12/12
DuckDB records	            1,265
Reconciliation status	RECONCILED

10. Scope and Handover Boundaries

This task covers source-file loading, row-count reconciliation, row accounting, and original-file integrity verification.

The following activities are outside the scope of Task 1 and remain part of the wider team workflow:

Column-level data validation and data-quality checks.

Duplicate and test/demo transaction investigation.

Row classification as loaded, corrected, or set aside following review.

Quantity standardisation and farmer identifier coding.

Market data integration and business analytics.

The current loading report records all source rows as LOADED, with zero corrections and zero set-aside rows. This is a loading outcome, not confirmation that all records have passed subsequent business or data-quality validation.

11. Final Task 1 Outcome

The technical loading and reconciliation requirements have been completed and verified.

Acceptance criterion

Result

All twelve monthly files loaded                 Completed

Original and loaded row counts reconciled       Completed

Loaded plus set-aside equals source rows        Completed

Zero unaccounted rows                           Verified

Original files unchanged                        Verified by 12 matching checksums

Raw database total matches source total         Verified: 1,265 rows

Monthly database counts match source files      Verified

Final status: Task 1 – Technical loading and reconciliation completed. Supporting scripts and evidence reports are available for team review and handover.

Confidentiality note: Original client transaction files and the local DuckDB database contain client data. They should remain in the approved project environment and must not be uploaded to a public GitHub repository.