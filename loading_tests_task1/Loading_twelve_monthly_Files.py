
from pathlib import Path
import pandas as pd
import duckdb

print("Loading Script started")

# Folder containing the 12 original monthly CSV files
# Resolve paths relative to the repository root
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Folder containing the 12 original monthly CSV files
DATA_FOLDER = PROJECT_ROOT / "data" / "raw"

# Local database location
DB_FOLDER = PROJECT_ROOT / "data" / "processed"
DB_FOLDER.mkdir(parents=True, exist_ok=True)

DB_PATH = DB_FOLDER / "harvestiq.duckdb"

CSV_FILES = sorted(DATA_FOLDER.glob("*.csv"))

if len(CSV_FILES) != 12:
    raise ValueError(
        f"Expected 12 monthly CSV files, found {len(CSV_FILES)}."
    )

print(f"Total CSV files found: {len(CSV_FILES)}")

monthly_data = []

# Read each CSV and track its original file and row number
for file in CSV_FILES:
    df = pd.read_csv(
        file,
        dtype="string",
        keep_default_na=False
    )

    df.insert(0, "source_file", file.name)
    df.insert(1, "source_row_number", range(1, len(df) + 1))

    monthly_data.append(df)

    print(f"Loaded {file.name}: {len(df)} rows")

# Combine all monthly files
combined_df = pd.concat(monthly_data, ignore_index=True)

# Connect to DuckDB
con = duckdb.connect(str(DB_PATH))

con.register("monthly_data", combined_df)

# Recreate the raw table with source tracking
con.execute("""
    CREATE OR REPLACE TABLE raw_transaction AS
    SELECT * FROM monthly_data
""")

# Verify total records
total_records = con.execute(
    "SELECT COUNT(*) FROM raw_transaction"
).fetchone()[0]

print("\nDatabase loading completed successfully!")
print(f"Total records in database: {total_records}")

# Verify records by source file
result = con.execute("""
    SELECT
        source_file,
        COUNT(*) AS row_count,
        MIN(source_row_number) AS first_source_row,
        MAX(source_row_number) AS last_source_row
    FROM raw_transaction
    GROUP BY source_file
    ORDER BY source_file
""").fetchdf()

print("\nMonthly database row counts:")
print(result.to_string(index=False))

con.close()

print("\nSource file and row tracking completed.")
