
from pathlib import Path
import pandas as pd
import duckdb

# Project paths
# Original monthly CSV folder
PROJECT_ROOT = Path(__file__).resolve().parent

DATA_FOLDER = ( PROJECT_ROOT/"Data"/"BANSAL_paddy_wheat_book_Dec25_Nov26")

DB_PATH = Path("data/processed/harvestiq.duckdb")
OUTPUT_FOLDER = Path("data/processed")
OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)

# Check that the database exists
if not DB_PATH.exists():
    raise FileNotFoundError(f"Database not found: {DB_PATH}")

# Connect to the database
con = duckdb.connect(str(DB_PATH), read_only=True)

# Get loaded row counts from DuckDB
loaded_counts = con.execute("""
    SELECT
        source_file,
        COUNT(*) AS loaded_rows
    FROM raw_transaction
    GROUP BY source_file
""").fetchdf()

loaded_lookup = dict(
    zip(loaded_counts["source_file"], loaded_counts["loaded_rows"])
)

# Create file-wise reconciliation
reconciliation = []

for file in sorted(DATA_FOLDER.glob("*.csv")):
    original_df = pd.read_csv(
        file,
        dtype="string",
        keep_default_na=False
    )

    original_rows = len(original_df)
    loaded_rows = int(loaded_lookup.get(file.name, 0))

    difference = original_rows - loaded_rows

    reconciliation.append({
        "source_file": file.name,
        "original_rows": original_rows,
        "loaded_rows": loaded_rows,
        "corrected_rows": 0,
        "set_aside_rows": 0,
        "unaccounted_rows": difference,
        "reconciliation_status": (
            "RECONCILED" if difference == 0 else "MISMATCH"
        )
    })

reconciliation_df = pd.DataFrame(reconciliation)

# Save file-wise report
reconciliation_path = (
    OUTPUT_FOLDER / "loading_reconciliation_by_file.csv"
)
reconciliation_df.to_csv(reconciliation_path, index=False)

# Create row-level accounting report
row_accounting = con.execute("""
    SELECT
        source_file,
        source_row_number,
        'LOADED' AS loading_status,
        'Loaded into raw_transaction; validation pending'
            AS loading_note
    FROM raw_transaction
    ORDER BY source_file, source_row_number
""").fetchdf()

row_accounting_path = OUTPUT_FOLDER / "row_accounting.csv"
row_accounting.to_csv(row_accounting_path, index=False)

# Print final summary
total_original = int(reconciliation_df["original_rows"].sum())
total_loaded = int(reconciliation_df["loaded_rows"].sum())
total_unaccounted = int(reconciliation_df["unaccounted_rows"].sum())

print("\n========== LOADING RECONCILIATION ==========")
print(reconciliation_df.to_string(index=False))

print("\n========== FINAL SUMMARY ==========")
print(f"Monthly files processed: {len(reconciliation_df)}")
print(f"Original records: {total_original}")
print(f"Loaded records: {total_loaded}")
print("Corrected during loading: 0")
print("Set aside during loading: 0")
print(f"Unaccounted records: {total_unaccounted}")

if total_original == total_loaded and total_unaccounted == 0:
    print("\nRESULT: ALL SOURCE ROWS ACCOUNTED FOR")
else:
    print("\nRESULT: PLEASE INVESTIGATE THE MISMATCH")

print("\nReports saved:")
print(reconciliation_path)
print(row_accounting_path)

con.close()
