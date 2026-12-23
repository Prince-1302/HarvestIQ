import duckdb

con = duckdb.connect(
    "data/processed/harvestiq.duckdb",
    read_only=True
)

print("\nFINAL CLASSIFICATION SUMMARY:")

print(con.execute("""
    SELECT status, COUNT(*) AS total_records
    FROM raw_transaction
    GROUP BY status
    ORDER BY status
""").df())

print("\nUNCLASSIFIED RECORDS:")

print(con.execute("""
    SELECT COUNT(*)
    FROM raw_transaction
    WHERE status IS NULL OR TRIM(status) = ''
""").fetchone())

print("\nSET-ASIDE TABLE COUNT:")

print(con.execute("""
    SELECT COUNT(*)
    FROM set_aside_transactions
""").fetchone())

con.close()