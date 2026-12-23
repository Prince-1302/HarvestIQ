import duckdb

con = duckdb.connect(
    "data/processed/harvestiq.duckdb",
    read_only=True
)

print("\nSET-ASIDE REASON VALIDATION:")

print(con.execute("""
    SELECT
        COUNT(*) AS total_set_aside,
        COUNT(status_reason) AS records_with_reason,
        COUNT(*) FILTER (
            WHERE status_reason IS NULL
               OR TRIM(status_reason) = ''
        ) AS missing_reason
    FROM raw_transaction
    WHERE status = 'set aside'
""").df())

print("\nREASON BREAKDOWN:")

print(con.execute("""
    SELECT
        status_reason,
        COUNT(*) AS total_records
    FROM raw_transaction
    WHERE status = 'set aside'
    GROUP BY status_reason
""").df())

con.close()