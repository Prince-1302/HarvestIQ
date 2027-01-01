from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
OUTPUTS = ROOT / "outputs"

PROCESSED.mkdir(parents=True, exist_ok=True)
OUTPUTS.mkdir(parents=True, exist_ok=True)

project_start = pd.Timestamp("2025-12-01")
project_end = pd.Timestamp("2026-11-30")

all_data = []
summary = []
quality = []

for file in sorted(RAW.glob("*.csv")):
    df = pd.read_csv(file)

    df["Arrival_Date"] = pd.to_datetime(
        df["Arrival_Date"], dayfirst=True, errors="coerce"
    )

    df["Source_File"] = file.name
    commodity = df["Commodity"].iloc[0]
    khanna_mask = df["Market"].astype(str).str.contains(
        "Khanna", case=False, na=False
    )

    earliest = df["Arrival_Date"].min()
    latest = df["Arrival_Date"].max()

    summary.append({
        "Commodity": commodity,
        "Total_Records": len(df),
        "Earliest_Date": earliest.date() if pd.notna(earliest) else None,
        "Latest_Date": latest.date() if pd.notna(latest) else None,
        "Unique_Markets": df["Market"].nunique(),
        "Khanna_Records": int(khanna_mask.sum()),
        "Other_Market_Records": int((~khanna_mask).sum()),
        "Arrival_Quantity_Available": False,
        "Project_Period": "2025-12-01 to 2026-11-30",
        "Full_12_Month_Coverage": bool(
            pd.notna(earliest)
            and pd.notna(latest)
            and earliest <= project_start
            and latest >= project_end
        )
    })

    quality.append({
        "Commodity": commodity,
        "Total_Records": len(df),
        "Missing_Arrival_Dates": int(df["Arrival_Date"].isna().sum()),
        "Missing_Market": int(df["Market"].isna().sum()),
        "Missing_Min_Price": int(df["Min_Price"].isna().sum()),
        "Missing_Max_Price": int(df["Max_Price"].isna().sum()),
        "Missing_Modal_Price": int(df["Modal_Price"].isna().sum()),
        "Arrival_Quantity_Column_Present": False,
        "Khanna_Records": int(khanna_mask.sum())
    })

    all_data.append(df)

combined = pd.concat(all_data, ignore_index=True)

khanna = combined[
    combined["Market"].astype(str).str.contains(
        "Khanna", case=False, na=False
    )
].copy()

regional = combined.drop(index=khanna.index).copy()

# Save processed datasets; original raw files remain unchanged.
combined.to_csv(PROCESSED / "all_ludhiana_market_prices.csv", index=False)
khanna.to_csv(OUTPUTS / "khanna_market_prices.csv", index=False)
regional.to_csv(OUTPUTS / "ludhiana_reference_prices.csv", index=False)

pd.DataFrame(summary).to_csv(
    OUTPUTS / "market_data_coverage_summary.csv", index=False
)

pd.DataFrame(quality).to_csv(
    OUTPUTS / "data_quality_report.csv", index=False
)

print("\nWEEK 3 TASK 1 - OUTPUT GENERATION COMPLETE")
print("Total records:", len(combined))
print("Khanna records:", len(khanna))
print("Regional reference records:", len(regional))
print("\nCreated files:")
print("1. outputs/market_data_coverage_summary.csv")
print("2. outputs/khanna_market_prices.csv")
print("3. outputs/ludhiana_reference_prices.csv")
print("4. outputs/data_quality_report.csv")
print("5. data/processed/all_ludhiana_market_prices.csv")
