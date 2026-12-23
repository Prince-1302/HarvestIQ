import duckdb
import pandas as pd

db_path = "data/processed/harvestiq.duckdb"

con = duckdb.connect(db_path, read_only=True)

query = """
SELECT
    source_file,
    source_row_number,
    TXN_NO,
    QTY,
    RATE,
    AMOUNT
FROM raw_transaction
"""

df = con.execute(query).df()
con.close()

numeric_columns = ["QTY", "RATE", "AMOUNT"]

for column in numeric_columns:
    df[column + "_numeric"] = pd.to_numeric(
        df[column].astype(str).str.strip(),
        errors="coerce"
    )

print("\nNUMERIC VALIDATION SUMMARY:")

for column in numeric_columns:
    invalid_count = df[column + "_numeric"].isna().sum()

    print(f"\n{column}")
    print("Valid:", len(df) - invalid_count)
    print("Invalid or missing:", invalid_count)

    if invalid_count > 0:
        print("\nInvalid records:")
        print(
            df[df[column + "_numeric"].isna()][
                ["source_file", "source_row_number", "TXN_NO", column]
            ].to_string(index=False)
        )