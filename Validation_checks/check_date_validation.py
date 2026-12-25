import duckdb
import pandas as pd

db_path = "data/processed/harvestiq.duckdb"

con = duckdb.connect(db_path, read_only=True)

query = """
SELECT
    source_file,
    source_row_number,
    TXN_NO,
    TXN_DATE
FROM raw_transaction
ORDER BY source_file, source_row_number
"""

df = con.execute(query).df()
con.close()

def validate_date(value):
    if pd.isna(value) or str(value).strip() == "":
        return "MISSING"

    value = str(value).strip()

    formats = [
        "%d-%m-%Y",
    "%d/%m/%Y",
    "%d-%m-%y",
    "%d/%m/%y",
    "%Y-%m-%d",
    "%d-%b-%y",
    "%d-%b-%Y",
    "%d/%b/%y",
    "%d/%b/%Y"
    ]

    for fmt in formats:
        try:
            pd.to_datetime(value, format=fmt, errors="raise")
            return "VALID"
        except ValueError:
            continue

    return "INVALID"

df["date_validation"] = df["TXN_DATE"].apply(validate_date)

print("\nDATE VALIDATION SUMMARY:")
print(df["date_validation"].value_counts())

print("\nINVALID OR MISSING DATE RECORDS:")
print(
    df[df["date_validation"] != "VALID"][
        ["source_file", "source_row_number", "TXN_NO",
         "TXN_DATE", "date_validation"]
    ].to_string(index=False)
)
print("\nINVALID DATE VALUES AND FREQUENCY:")

print(
    df[df["date_validation"] == "INVALID"]
    ["TXN_DATE"]
    .value_counts()
    .to_string()
)

print("\nSAMPLE INVALID DATE RECORDS:")

print(
    df[df["date_validation"] == "INVALID"][
        ["source_file", "source_row_number", "TXN_NO", "TXN_DATE"]
    ]
    .head(30)
    .to_string(index=False)
)