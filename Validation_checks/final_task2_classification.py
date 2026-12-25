import duckdb
import shutil
import os

db_path = "data/processed/harvestiq.duckdb"
backup_path = "data/processed/harvestiq_before_task2_classification.duckdb"

# STEP 1: Create database backup
if not os.path.exists(db_path):
    raise FileNotFoundError(f"Database not found: {db_path}")

if os.path.exists(backup_path):
    raise FileExistsError(
        f"Backup already exists: {backup_path}\n"
        "Please rename the existing backup before running this script."
    )

shutil.copy2(db_path, backup_path)
print("Database backup created successfully.")

# STEP 2: Connect to database
con = duckdb.connect(db_path)

try:
    con.execute("BEGIN TRANSACTION")

    # STEP 3: Identify duplicate copies using the previously
    # reviewed business fields.
    con.execute("""
        CREATE OR REPLACE TEMP TABLE duplicate_review AS
        SELECT
            source_file,
            source_row_number,
            status,
            ROW_NUMBER() OVER (
                PARTITION BY
                    TXN_NO,
                    TXN_DATE,
                    TYPE,
                    PARTY_CODE,
                    PARTY_NAME,
                    QTY,
                    UNIT,
                    RATE,
                    AMOUNT,
                    MARKET,
                    PAY_DATE,
                    REMARKS,
                    MOISTURE,
                    COMMISSION
                ORDER BY source_file, source_row_number
            ) AS duplicate_rank,
            COUNT(*) OVER (
                PARTITION BY
                    TXN_NO,
                    TXN_DATE,
                    TYPE,
                    PARTY_CODE,
                    PARTY_NAME,
                    QTY,
                    UNIT,
                    RATE,
                    AMOUNT,
                    MARKET,
                    PAY_DATE,
                    REMARKS,
                    MOISTURE,
                    COMMISSION
            ) AS group_size
        FROM raw_transaction
    """)

    # STEP 4: Set aside duplicate copies that are not
    # already set aside for missing PARTY_CODE.
    con.execute("""
        UPDATE raw_transaction AS r
        SET
            status = 'set aside',
            status_reason =
                'Duplicate candidate: matching transaction details '
                || 'found in another source row; retained the first '
                || 'occurrence for review.',
            correction_details = NULL
        FROM duplicate_review AS d
        WHERE r.source_file = d.source_file
          AND r.source_row_number = d.source_row_number
          AND d.duplicate_rank > 1
          AND d.group_size > 1
          AND (
              r.status IS NULL
              OR TRIM(r.status) = ''
          )
    """)

    # STEP 5: Mark all remaining unclassified records as loaded.
    con.execute("""
        UPDATE raw_transaction
        SET
            status = 'loaded',
            status_reason =
                'Passed the completed initial validation checks; '
                || 'no unresolved issue identified in the checks performed.',
            correction_details = NULL
        WHERE status IS NULL
           OR TRIM(status) = ''
    """)

    # STEP 6: Refresh set-aside table.
    con.execute("""
        CREATE TABLE IF NOT EXISTS set_aside_transactions AS
        SELECT * FROM raw_transaction WHERE 1 = 0
    """)

    con.execute("DELETE FROM set_aside_transactions")

    con.execute("""
        INSERT INTO set_aside_transactions
        SELECT *
        FROM raw_transaction
        WHERE status = 'set aside'
    """)

    # STEP 7: Display final classification.
    summary = con.execute("""
        SELECT status, COUNT(*) AS total_records
        FROM raw_transaction
        GROUP BY status
        ORDER BY status
    """).df()

    total = con.execute("""
        SELECT COUNT(*) FROM raw_transaction
    """).fetchone()[0]

    print("\n========== TASK 2 CLASSIFICATION SUMMARY ==========")
    print(summary.to_string(index=False))
    print("\nTotal records:", total)

    print("\nSet-aside reason summary:")

    reasons = con.execute("""
        SELECT status_reason, COUNT(*) AS total_records
        FROM raw_transaction
        WHERE status = 'set aside'
        GROUP BY status_reason
        ORDER BY total_records DESC
    """).df()

    print(reasons.to_string(index=False))

    con.execute("COMMIT")
    print("\nTask 2 classification committed successfully.")

except Exception:
    con.execute("ROLLBACK")
    raise

finally:
    con.close()