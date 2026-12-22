
## 11. How to Set Up the Project on Another Computer

### Step 1: Get the GitHub repository

Clone the project:

    git clone https://github.com/Prince-1302/HarvestIQ.git

Open the project folder in VS Code and switch to:

    git checkout task/loading-validation

### Step 2: Set up Python

Use Python 3.11 and create a virtual environment:

    py -3.11 -m venv .venv

Activate it:

    .\.venv\Scripts\Activate.ps1

Install the required packages:

    pip install pandas duckdb

If requirements.txt is available, install the complete project dependencies using:

    pip install -r requirements.txt

### Step 3: Obtain the original client data

Download all 12 monthly CSV files from the team's approved private sharing location.

Save them inside:

    Data/BANSAL_paddy_wheat_book_Dec25_Nov26/

Do not upload the original client data to the public GitHub repository.

### Step 4: Update the local data path

Open:

    tests/Loading_twelve_monthly_Files.py

Update DATA_FOLDER to:

    DATA_FOLDER = Path(
        "Data/BANSAL_paddy_wheat_book_Dec25_Nov26"
    )

This assumes the data folder is inside the project root.

### Step 5: Recreate the database

Run:

    python tests/Loading_twelve_monthly_Files.py

This creates the local DuckDB database and loads all 1,265 records.

### Step 6: Generate reconciliation reports

Run:

    python tests/create_loading_report.py

This generates the file-wise reconciliation and row-accounting reports inside data/processed/.

### Step 7: Continue with the next project task

The next team member can use the raw_transaction table in DuckDB as the starting point for their assigned work.

The database can be queried using Python and DuckDB. There is no need to repeat the initial loading process if the local database already exists and is up to date.

### Important Notes

- Each team member needs their own local Python environment.
- Original client CSV files must be shared privately.
- The database and generated reports are stored locally.
- Do not commit confidential client data or database files to public GitHub.
- Keep the original source files unchanged.





--------------------------------------------------------------------------------





# Task 1 – Data Loading and Reconciliation Handover

**Project:** HarvestIQ – Data Foundation and Market Analysis  
**Client:** Bansal and Sons Commission Agents  
**Task:** Task 1 – Loading the 12 Monthly Transaction Files  
**Status:** Loading and reconciliation completed  
**Reporting Period:** December 2025 – November 2026

---

## 1. Purpose of Task 1

The purpose of Task 1 was to load all 12 monthly transaction CSV files provided by the client into a central database.

Before the next project stage begins, we need to make sure that:

- All 12 monthly files have been identified and read successfully.
- All original transaction records have been loaded into the database.
- The number of records in the database matches the number of records in the original files.
- Every loaded record can be traced back to its original file and row number.
- No source records have been silently removed during loading.

The aim is to provide a reliable starting point for the remaining project work.

## 2. Input Files Reviewed

The client provided 12 monthly CSV files covering December 2025 to November 2026.

The following files were processed:

| Month | Original rows |
|---|---:|
| December 2025 | 44 |
| January 2026 | 22 |
| February 2026 | 24 |
| March 2026 | 31 |
| April 2026 | 271 |
| May 2026 | 189 |
| June 2026 | 31 |
| July 2026 | 24 |
| August 2026 | 29 |
| September 2026 | 89 |
| October 2026 | 278 |
| November 2026 | 233 |
| **Total** | **1,265** |

All 12 files were successfully identified and read using Python and pandas.

## 3. Original File Structure

All 12 monthly files contain the same 18 original columns:

1. TXN_NO
2. TXN_DATE
3. TYPE
4. PARTY_CODE
5. PARTY_NAME
6. MOBILE
7. VILLAGE
8. VARIETY
9. GRADE
10. QTY
11. UNIT
12. RATE
13. AMOUNT
14. MARKET
15. PAY_DATE
16. REMARKS
17. MOISTURE
18. COMMISSION

The original columns were retained during loading.

The CSV files were read using pandas with string data types and empty values preserved as empty strings. This avoids unintentionally changing the original values during the initial loading stage.

## 4. Tools and Technologies Used

The following tools were used:

- **Python 3.11:** Main programming language.
- **pandas:** Reading and combining the monthly CSV files.
- **DuckDB:** Storing the combined transaction records in a local database.
- **VS Code:** Writing and running the Python scripts.
- **Git and GitHub:** Maintaining project code and documentation.

## 5. How the Data Was Loaded

The loading process was completed in the following steps.

### Step 1: Locate the monthly files

The Python script identifies all CSV files inside the client's monthly data folder.

It checks how many CSV files are available before processing them.

### Step 2: Read each monthly file

Each CSV file is read separately using pandas.

The script records the number of rows read from each file and prints the result in the terminal.

### Step 3: Add source tracking information

Two additional columns were added:

- `source_file`: Stores the original monthly CSV filename.
- `source_row_number`: Stores the original data row number within that file, starting at 1 (excluding the header).

These columns help trace a database record back to its original location.

The original 18 transaction columns were not modified.

### Step 4: Combine the monthly files

All 12 monthly DataFrames were combined into one DataFrame using pandas.

### Step 5: Load into DuckDB

A local DuckDB database was created at:

`data/processed/harvestiq.duckdb`

The combined records were loaded into a table named:

`raw_transaction`

The table name is singular.

The table contains the original 18 columns and the two additional source-tracking columns.

### Step 6: Verify the database records

After loading, the script checked:

- Total number of records in the database.
- Number of records loaded from each source file.
- First and last source row numbers for each file.

The results matched the original CSV files.

## 6. Reconciliation Results

A separate reconciliation script was created to compare the original CSV row counts with the database row counts.

The following results were obtained:

| Reconciliation check | Result |
|---|---:|
| Monthly files processed | 12 |
| Original records | 1,265 |
| Records loaded into DuckDB | 1,265 |
| Corrected during loading | 0 |
| Set aside during loading | 0 |
| Unaccounted records | 0 |
| Files reconciled successfully | 12/12 |

**Final result: All 1,265 source rows are accounted for in the database.**

No records were corrected or set aside during the loading process.

This confirms successful loading and row-count reconciliation. It does not mean that the records have already passed data-quality validation.

## 7. Generated Files and Project Structure

The following scripts were created:

| File | Purpose |
|---|---|
| `tests/inspect_monthly_files.py` | Inspects the monthly CSV files and their structure. |
| `tests/Loading_twelve_monthly_Files.py` | Loads the 12 monthly CSV files into DuckDB. |
| `tests/create_loading_report.py` | Compares original and loaded row counts and generates reports. |

The local output files are:

| Output file | Purpose |
|---|---|
| `data/processed/harvestiq.duckdb` | Local database containing the loaded transaction records. |
| `data/processed/loading_reconciliation_by_file.csv` | File-wise original and loaded row-count comparison. |
| `data/processed/row_accounting.csv` | Row-level source tracking and loading status. |

The row-accounting report records each source file, source row number, loading status (`LOADED`) and a note that validation is pending.

These output files are generated locally and are excluded from Git. They should not be uploaded to a public GitHub repository because they contain client transaction data.

## 8. What Has Not Been Done Yet

Task 1 covers loading and reconciliation. The following activities should not be considered completed as part of this task:

- Checking missing values across all columns.
- Investigating duplicate transaction numbers.
- Checking invalid dates and transaction types.
- Investigating unusual quantities, rates and amounts.
- Identifying possible test or sample records.
- Checking business rules and transaction consistency.
- Converting quantities into a common unit for analysis.
- Applying farmer anonymisation to downstream outputs.

These activities need to be handled in the relevant validation and data-preparation stages.

The original source values have been retained so that future corrections can be reviewed and traced.

## 9. Instructions for the Next Team Member

Before starting Task 2, please make sure you have:

1. Access to the 12 original monthly CSV files through the approved secure project-sharing method.
2. Access to the Python scripts in the GitHub repository.
3. Python 3.11 and the required project dependencies installed.
4. Access to the local DuckDB database, or the ability to recreate it by running the loading script.

If the database needs to be recreated, run the following command from the project root after configuring the correct local data-folder path:

```powershell
python tests/Loading_twelve_monthly_Files.py
```

To recreate the reconciliation reports, run:

```powershell
python tests/create_loading_report.py
```

To query the loaded transaction table using Python and DuckDB:

```python
import duckdb

con = duckdb.connect(
    "data/processed/harvestiq.duckdb",
    read_only=True
)

print(
    con.execute(
        "SELECT COUNT(*) FROM raw_transaction"
    ).fetchone()
)

con.close()
```

The expected record count is 1,265.

**Important:** The database and source CSV files are local and are not included in the public GitHub repository. If another team member needs them, they must be shared through an approved secure channel. The source folder path in the loading script may also need to be updated on their computer.

## 10. Handover Summary

Task 1 has successfully loaded all 12 monthly transaction files into DuckDB.

All 1,265 original records have been accounted for, and the monthly row counts match the database records.

Source filenames and row numbers have been added to support traceability.

The loading and reconciliation stage is complete. The next project stage can proceed using the loaded raw transaction data, subject to the next team member receiving secure access to the source files and database.

**Task 1 Status: Loading and Reconciliation Completed**