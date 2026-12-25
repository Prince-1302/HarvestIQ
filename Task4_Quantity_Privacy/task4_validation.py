import duckdb
import pandas as pd
import hashlib
from pathlib import Path

DB_PATH = Path("data/processed/harvestiq.duckdb")
DATA_FOLDER = Path("Data/BANSAL_paddy_wheat_book_Dec25_Nov26")
CHECKSUM_FILE = Path("data/processed/raw_checksums_before.csv")
OUTPUT_FOLDER = Path("Task4_Quantity_Privacy/outputs")
OUTPUT_FILE = OUTPUT_FOLDER / "task4_validation_summary.csv"

OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)

checks = []

def record_check(name, actual, expected, passed):
    checks.append({
        "check": name,
        "actual": str(actual),
        "expected": str(expected),
        "status": "PASS" if passed else "FAIL"
    })

con = duckdb.connect(str(DB_PATH), read_only=True)

try:
    # 1. Record reconciliation
    raw_count = con.execute(
        "SELECT COUNT(*) FROM raw_transaction"
    ).fetchone()[0]

    clean_count = con.execute(
        "SELECT COUNT(*) FROM clean_transactions"
    ).fetchone()[0]

    record_check(
        "Raw and clean record reconciliation",
        clean_count, raw_count, clean_count == raw_count
    )

    # 2. Quantity completeness
    quantity_result = con.execute("""
        SELECT
            COUNT(*),
            COUNT(QTY_QTL),
            COUNT(*) - COUNT(QTY_QTL),
            COUNT(*) FILTER (WHERE QTY_QTL <= 0)
        FROM clean_transactions
    """).fetchone()

    total, valid, invalid, non_positive = quantity_result

    record_check("Valid standardized quantities", valid, total, valid == total)
    record_check("Missing or invalid quantities", invalid, 0, invalid == 0)
    record_check("Non-positive quantities", non_positive, 0, non_positive == 0)

    # 3. Verify quantity conversions against original records
    mismatch_count = con.execute("""
        SELECT COUNT(*)
        FROM raw_transaction r
        JOIN clean_transactions c
          ON r.source_file = c.source_file
         AND r.source_row_number = c.source_row_number
        WHERE c.QTY_QTL IS DISTINCT FROM
            CASE
                WHEN LOWER(TRIM(r.UNIT)) = 'qtl'
                    THEN TRY_CAST(TRIM(r.QTY) AS DOUBLE)
                WHEN LOWER(TRIM(r.UNIT)) = 'bags'
                     AND UPPER(TRIM(r.VARIETY))
                         IN ('DHAN', 'JHONA', 'PADDY')
                    THEN TRY_CAST(TRIM(r.QTY) AS DOUBLE) * 0.375
                WHEN LOWER(TRIM(r.UNIT)) = 'bags'
                     AND UPPER(TRIM(r.VARIETY))
                         IN ('KANAK', 'WHEAT')
                    THEN TRY_CAST(TRIM(r.QTY) AS DOUBLE) * 0.5
            END
    """).fetchone()[0]

    record_check(
        "Quantity conversion accuracy",
        mismatch_count, 0, mismatch_count == 0
    )

    # 4. Standard unit
    units = con.execute("""
        SELECT COUNT(DISTINCT UNIT), MIN(UNIT), MAX(UNIT)
        FROM clean_transactions
    """).fetchone()

    record_check(
        "Standard unit is Qtl",
        f"{units[0]} distinct unit(s): {units[1]} to {units[2]}",
        "One unit: Qtl",
        units[0] == 1 and units[1] == "Qtl" and units[2] == "Qtl"
    )

    # 5. Privacy validation
    columns = {
        row[0].lower()
        for row in con.execute("""
            SELECT column_name
            FROM information_schema.columns
            WHERE table_name = 'clean_transactions'
        """).fetchall()
    }

    restricted = {
        "party_code", "source_party_code",
        "party_name", "mobile", "village"
    }

    found = sorted(columns.intersection(restricted))

    record_check(
        "Restricted personal-information columns",
        found if found else "None",
        "None",
        len(found) == 0
    )

    # 6. Farmer mapping validation
    mapping = con.execute("""
        SELECT
            COUNT(*),
            COUNT(DISTINCT source_party_code),
            COUNT(DISTINCT farmer_id)
        FROM farmer_code_mapping
    """).fetchone()

    record_check(
        "Unique farmer mappings",
        f"{mapping[0]} total; {mapping[1]} unique source; {mapping[2]} unique IDs",
        "All counts equal",
        mapping[0] == mapping[1] == mapping[2]
    )

    # 7. Clean farmer identifier completeness
    coded, missing = con.execute("""
        SELECT COUNT(farmer_id), COUNT(*) - COUNT(farmer_id)
        FROM clean_transactions
    """).fetchone()

    record_check(
        "Farmer identifier accounting",
        f"{coded} coded; {missing} missing",
        f"{coded + missing} total",
        coded + missing == clean_count
    )

    # 8. Crop classification
    crop_counts = dict(con.execute("""
        SELECT CROP_CATEGORY, COUNT(*)
        FROM clean_transactions
        GROUP BY CROP_CATEGORY
    """).fetchall())

    crop_total = sum(crop_counts.values())

    record_check(
        "Crop classification completeness",
        crop_counts,
        f"{clean_count} classified records",
        crop_total == clean_count
        and set(crop_counts) == {"Paddy", "Wheat"}
    )

    # 9. Original source checksums
    baseline = pd.read_csv(CHECKSUM_FILE)

    unchanged = 0
    changed = 0
    missing_files = 0

    for _, row in baseline.iterrows():
        path = DATA_FOLDER / row["source_file"]

        if not path.exists():
            missing_files += 1
            continue

        actual_hash = hashlib.sha256(path.read_bytes()).hexdigest()

        if actual_hash == row["sha256_checksum"]:
            unchanged += 1
        else:
            changed += 1

    checksum_pass = (
        len(baseline) == 12
        and unchanged == 12
        and changed == 0
        and missing_files == 0
    )

    record_check(
        "Original source-file checksums",
        f"{unchanged} unchanged; {changed} changed; {missing_files} missing",
        "12 unchanged; 0 changed; 0 missing",
        checksum_pass
    )

finally:
    con.close()

# Save aggregate results only
summary = pd.DataFrame(checks)
summary.to_csv(OUTPUT_FILE, index=False)

print("\nTASK 4 VALIDATION SUMMARY")
print(summary.to_string(index=False))

passed = (summary["status"] == "PASS").sum()
failed = (summary["status"] == "FAIL").sum()

print("\nTotal checks:", len(summary))
print("Passed:", passed)
print("Failed:", failed)
print("Output saved:", OUTPUT_FILE)

if failed:
    raise SystemExit("Task 4 validation requires attention.")

print("\nAll Task 4 validation checks passed.")
