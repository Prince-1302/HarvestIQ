import duckdb
import pandas as pd

db_path = "data/processed/harvestiq.duckdb"

con = duckdb.connect(db_path, read_only=True)

df = con.execute("""
    SELECT
        source_file,
        source_row_number,
        TXN_NO,
        TYPE,
        QTY,
        UNIT,
        RATE,
        AMOUNT
    FROM raw_transaction
""").df()

con.close()

for column in ["QTY", "RATE", "AMOUNT"]:
    df[column] = pd.to_numeric(df[column], errors="coerce")

df["expected_amount"] = df["QTY"] * df["RATE"]
df["difference"] = df["AMOUNT"] - df["expected_amount"]

df["amount_check"] = df["difference"].abs() <= 0.01

matched = int(df["amount_check"].sum())
mismatched = int((~df["amount_check"]).sum())

print("\n========== AMOUNT CONSISTENCY SUMMARY ==========")
print("Total records:", len(df))
print("Amount matched:", matched)
print("Amount mismatched:", mismatched)
print("================================================")

print("\nFIRST 10 AMOUNT MISMATCHES:")

print(
    df.loc[~df["amount_check"]].head(10)[
        ["TXN_NO", "TYPE", "QTY", "UNIT", "RATE",
         "AMOUNT", "expected_amount", "difference"]
    ].to_string(index=False)
)