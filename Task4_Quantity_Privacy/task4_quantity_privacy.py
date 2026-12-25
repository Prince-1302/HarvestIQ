import duckdb

DB_PATH = "data/processed/harvestiq.duckdb"

con = duckdb.connect(DB_PATH)

try:
    con.execute("BEGIN TRANSACTION")

    # Preserve existing farmer codes; add only new identifiers.
    con.execute("""
        CREATE TABLE IF NOT EXISTS farmer_code_mapping (
            source_party_code VARCHAR,
            farmer_id VARCHAR
        )
    """)

    new_codes = con.execute("""
        SELECT DISTINCT TRIM(r.PARTY_CODE)
        FROM raw_transaction r
        WHERE r.PARTY_CODE IS NOT NULL
          AND TRIM(r.PARTY_CODE) <> ''
          AND NOT EXISTS (
              SELECT 1
              FROM farmer_code_mapping m
              WHERE m.source_party_code = TRIM(r.PARTY_CODE)
          )
        ORDER BY TRIM(r.PARTY_CODE)
    """).fetchall()

    max_number = con.execute("""
        SELECT COALESCE(
            MAX(TRY_CAST(SUBSTR(farmer_id, 2) AS INTEGER)), 0
        )
        FROM farmer_code_mapping
    """).fetchone()[0]

    for index, (source_code,) in enumerate(new_codes, start=1):
        farmer_id = f"F{max_number + index:03d}"
        con.execute(
            "INSERT INTO farmer_code_mapping VALUES (?, ?)",
            [source_code, farmer_id]
        )

    # Rebuild clean dataset using the persistent mapping.
    con.execute("""
        CREATE OR REPLACE TABLE clean_transactions AS
        SELECT
            r.source_file,
            r.source_row_number,
            r.TXN_NO,
            r.TXN_DATE,
            r.TYPE,
            m.farmer_id,
            r.VARIETY,

            CASE
                WHEN UPPER(TRIM(r.VARIETY))
                    IN ('DHAN', 'JHONA', 'PADDY')
                    THEN 'Paddy'
                WHEN UPPER(TRIM(r.VARIETY))
                    IN ('KANAK', 'WHEAT')
                    THEN 'Wheat'
            END AS CROP_CATEGORY,

            r.GRADE,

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
            END AS QTY_QTL,

            'Qtl' AS UNIT,
            r.RATE,
            r.AMOUNT,
            r.MARKET,
            r.PAY_DATE,
            r.MOISTURE,
            r.COMMISSION

        FROM raw_transaction r
        LEFT JOIN farmer_code_mapping m
            ON NULLIF(TRIM(r.PARTY_CODE), '') = m.source_party_code
    """)

    # Aggregate checks only. Never print personal information.
    result = con.execute("""
        SELECT
            COUNT(*) AS total_records,
            COUNT(farmer_id) AS coded_records,
            COUNT(*) - COUNT(farmer_id) AS missing_codes,
            COUNT(QTY_QTL) AS valid_quantities,
            COUNT(DISTINCT UNIT) AS distinct_units
        FROM clean_transactions
    """).fetchone()

    print("Task 4 processing completed.")
    print("Total records:", result[0])
    print("Coded records:", result[1])
    print("Missing farmer codes:", result[2])
    print("Valid quantities:", result[3])
    print("Distinct units:", result[4])
    print("New farmer codes added:", len(new_codes))

    con.execute("COMMIT")

except Exception:
    con.execute("ROLLBACK")
    raise

finally:
    con.close()
