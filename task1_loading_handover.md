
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

1. Objective
Load the 12 monthly Bansal and Sons transaction CSV files (December 2025–November 2026) into DuckDB and confirm that every source row is accounted for and the original files remain unchanged.

2. Source data
- 12 monthly CSV files
- 18 columns in each file
- 1,265 total transaction rows
Month	Rows	Month	Rows
Dec 2025	44	Jun 2026	31
Jan 2026	22	Jul 2026	24
Feb 2026	24	Aug 2026	29
Mar 2026	31	Sep 2026	89
Apr 2026	271	Oct 2026	278
May 2026	189	Nov 2026	233
Total	1,265		

3. Work completed
- Loaded all 12 CSV files into data/processed/harvestiq.duckdb.
- Created the raw_transaction table.
- Added source_file and source_row_number to trace each loaded row to its source.
- Compared source and database row counts for every month.
- Recorded SHA-256 checksums before a fresh loading run and verified them afterwards.
Reconciliation result
Check	Result
Source rows	1,265
Rows loaded	1,265
Rows set aside during loading	0
Unaccounted rows	0
Monthly files reconciled	12 of 12
Checksum matches	12 of 12
Result: All source rows were accounted for, and all 12 original CSV files remained unchanged.

4. Scripts
Script	Purpose
tests/inspect_monthly_files.py	Inspects the monthly CSV files
tests/Loading_twelve_monthly_Files.py	Loads the files into DuckDB
tests/create_loading_report.py	Creates row-reconciliation reports
tests/check_raw_file_checksums.py	Checks that original CSV files are unchanged

5. Run instructions
Keep the original client CSV files in the local Data/BANSAL_paddy_wheat_book_Dec25_Nov26 folder. Do not commit client data, the DuckDB database, or generated reports to GitHub.

From the project root, activate the virtual environment and run:
python tests/Loading_twelve_monthly_Files.py
python tests/create_loading_report.py
python tests/check_raw_file_checksums.py verify
The checksum baseline command is only needed to create a new baseline before a fresh loading run:
python tests/check_raw_file_checksums.py baseline
If running the project on another computer, update the data-folder path in the scripts if necessary.

6. Important scope note
This handover confirms loading, row reconciliation and file-integrity checks only. It does not mean data-quality validation is complete. Duplicate or test rows, missing values, invalid dates, unusual values, business rules, unit conversions and anonymisation still need to be checked separately.

7. Handover status
Task 1 loading and reconciliation is complete and ready for the next stage. The validation work listed above remains separate.