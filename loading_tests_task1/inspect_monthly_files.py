from pathlib import Path
import pandas as pd

# Original monthly CSV folder
PROJECT_ROOT = Path(__file__).resolve().parent

DATA_FOLDER = ( PROJECT_ROOT/"Data"/"BANSAL_paddy_wheat_book_Dec25_Nov26")

# Find all CSV files
csv_files = sorted(DATA_FOLDER.glob("*.csv"))

print(f"Total CSV files found: {len(csv_files)}")

# Inspect each file
for file in csv_files:
    try:
        df = pd.read_csv(file)

        print(f"\nFile: {file.name}")
        print(f"Rows: {len(df)}")
        print(f"Columns: {len(df.columns)}")

    except Exception as error:
        print(f"\nCould not read {file.name}: {error}")


print("\nChecking column names:")

for file in csv_files:
    df = pd.read_csv(file)
    print(f"\n{file.name}")
    print(df.columns.tolist())