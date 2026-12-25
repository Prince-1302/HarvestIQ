import argparse
from datetime import datetime
import re
import zipfile
from pathlib import Path

import pandas as pd

COLUMNS = [
    "TXN_NO", "TXN_DATE", "TYPE", "PARTY_CODE", "PARTY_NAME", "MOBILE",
    "VILLAGE", "VARIETY", "GRADE", "QTY", "UNIT", "RATE", "AMOUNT",
    "MARKET", "PAY_DATE", "REMARKS", "MOISTURE", "COMMISSION",
]

DUPLICATE_FIELDS = COLUMNS.copy()
TEXT_FIELDS = [
    "TXN_NO", "TYPE", "PARTY_CODE", "PARTY_NAME", "VILLAGE",
    "VARIETY", "GRADE", "MARKET", "REMARKS",
]

RULES = {
    "TXN_NO": "Required; transaction ID matches BS followed by digits",
    "TXN_DATE": "Required; valid date within source month",
    "TYPE": "Required; recognised transaction type",
    "PARTY_CODE": "Required; letters followed by digits",
    "PARTY_NAME": "Required; non-blank text",
    "MOBILE": "Optional; when present, exactly 10 digits",
    "VILLAGE": "Optional; when present, non-blank text",
    "VARIETY": "Required; recognised paddy or wheat label",
    "GRADE": "Required; non-blank text",
    "QTY": "Required; positive numeric value",
    "UNIT": "Required; Qtl or Bags",
    "RATE": "Required; positive numeric value",
    "AMOUNT": "Required; non-negative numeric value",
    "MARKET": "Optional; when present, non-blank text",
    "PAY_DATE": "Optional; when present, valid date",
    "REMARKS": "Optional; when present, non-blank text",
    "MOISTURE": "Optional; when present, 0–100 percent or ok",
    "COMMISSION": "Optional; when present, 0–100 percent or yes",
}

TYPES = {"purchase", "j form", "farmer j-form", "sale", "private sale", "agency"}
VARIETIES = {"paddy", "dhan", "jhona", "wheat", "kanak"}
DATE_FORMATS = (
    "%d/%m/%y",
    "%d/%m/%Y",
    "%d-%m-%y",
    "%d-%m-%Y",
    "%d-%b-%y",
    "%d-%b-%Y",
    "%d/%b/%y",
    "%d/%b/%Y",
    "%Y-%m-%d",
)


def parse_date(value):
    if not value:
        return None
    for fmt in DATE_FORMATS:
        try:
            return pd.Timestamp(datetime.strptime(value, fmt))
        except ValueError:
            pass
    return None


def text(series):
    return series.fillna("").astype(str).str.strip()


def numeric(series):
    return pd.to_numeric(text(series), errors="coerce")


def valid_percentage(series, allow_ok=False):
    s = text(series).str.lower()
    number = pd.to_numeric(s.str.rstrip("%"), errors="coerce")
    valid = number.between(0, 100)
    if allow_ok:
        valid = valid | s.eq("ok")
    return valid


def read_input(args):
    if args.csv_dir:
        files = sorted(Path(args.csv_dir).glob("*.csv"))
        if not files:
            raise FileNotFoundError("No CSV files found in the supplied folder.")
        parts = [(f.name, pd.read_csv(f, dtype="string", keep_default_na=False)) for f in files]
    elif args.zip:
        with zipfile.ZipFile(args.zip) as archive:
            files = sorted(n for n in archive.namelist()
                           if n.lower().endswith(".csv") and not Path(n).name.startswith("~$"))
            if not files:
                raise FileNotFoundError("No CSV files found in the ZIP.")
            parts = [(Path(n).name, pd.read_csv(archive.open(n), dtype="string",
                                                keep_default_na=False)) for n in files]
    else:
        import duckdb
        with duckdb.connect(args.db, read_only=True) as con:
            return con.execute("SELECT * FROM raw_transaction").df()

    frames = []
    for name, frame in parts:
        frame.insert(0, "source_file", name)
        frame.insert(1, "source_row_number", range(1, len(frame) + 1))
        frames.append(frame)
    return pd.concat(frames, ignore_index=True)


def validate(group):
    g = group.copy()
    for col in COLUMNS:
        if col not in g.columns:
            g[col] = pd.NA
    s = {c: text(g[c]) for c in COLUMNS}
    present = {c: s[c].ne("") for c in COLUMNS}
    txn_dates = s["TXN_DATE"].map(parse_date)
    pay_dates = s["PAY_DATE"].map(parse_date)
    file_name = str(g["source_file"].iloc[0])
    month = re.search(r"(\d{4})_(\d{2})\.csv$", file_name, re.I)
    if month:
        year, m = map(int, month.groups())
        date_in_month = txn_dates.map(lambda d: d is not None and d.year == year and d.month == m)
    else:
        date_in_month = pd.Series(False, index=g.index)

    checks = {
        "TXN_NO": s["TXN_NO"].str.fullmatch(r"BS\d+"),
        "TXN_DATE": date_in_month,
        "TYPE": s["TYPE"].str.lower().isin(TYPES),
        "PARTY_CODE": s["PARTY_CODE"].str.fullmatch(r"[A-Za-z]+\d+"),
        "PARTY_NAME": present["PARTY_NAME"],
        "MOBILE": s["MOBILE"].str.fullmatch(r"\d{10}"),
        "VILLAGE": present["VILLAGE"],
        "VARIETY": s["VARIETY"].str.lower().isin(VARIETIES),
        "GRADE": present["GRADE"],
        "QTY": numeric(g["QTY"]).gt(0),
        "UNIT": s["UNIT"].str.lower().isin({"qtl", "bags"}),
        "RATE": numeric(g["RATE"]).gt(0),
        "AMOUNT": numeric(g["AMOUNT"]).ge(0),
        "MARKET": present["MARKET"],
        "PAY_DATE": pay_dates.notna(),
        "REMARKS": present["REMARKS"],
        "MOISTURE": valid_percentage(g["MOISTURE"], allow_ok=True),
        "COMMISSION": valid_percentage(g["COMMISSION"]) | s["COMMISSION"].str.lower().eq("yes"),
    }
    optional = {"MOBILE", "VILLAGE", "MARKET", "PAY_DATE", "REMARKS", "MOISTURE", "COMMISSION"}
    return g, checks, present, optional


def main():
    parser = argparse.ArgumentParser()
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--db", default="data/processed/harvestiq.duckdb")
    source.add_argument("--csv-dir")
    source.add_argument("--zip")
    parser.add_argument("--output", default="data/processed/task3_validation")
    args = parser.parse_args()

    df = read_input(args)

    required_metadata = {"source_file", "source_row_number"}

    if not required_metadata.issubset(df.columns):
        raise ValueError(
            "Input is missing source_file or source_row_number."
        )

    if df[list(required_metadata)].isna().any().any():
        raise ValueError("Source tracking contains null values.")

    if df.duplicated(
        subset=["source_file", "source_row_number"]
    ).any():
        raise ValueError("Duplicate source row identifiers found.")

    file_count = df["source_file"].nunique()

    if file_count != 12:
        raise ValueError(
            f"Expected 12 monthly files, found {file_count}. "
            "Validation stopped."
        )

    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    reports, issues = [], []
    for source_file, group in df.groupby("source_file", sort=True):
        g, checks, present, optional = validate(group)
        print(f"\nValidating {source_file}: {len(g)} rows")
        for col in COLUMNS:
            if col not in group.columns:
                bad = pd.Series(True, index=g.index)
                warning = pd.Series(False, index=g.index)
                status = "MISSING_COLUMN"
            else:
                valid = checks[col].fillna(False)
                warning = ~present[col] if col in optional else pd.Series(False, index=g.index)
                bad = ~valid & ~warning
                status = "FAIL" if bad.any() else ("WARN" if warning.any() else "PASS")
            reports.append({
                "source_file": source_file, "column": col, "rule": RULES[col],
                "rows_checked": len(g), "failed_rows": int(bad.sum()),
                "optional_missing_rows": int(warning.sum()), "status": status,
            })
            print(f"  {col}: {status} | failed={int(bad.sum())} | optional_missing={int(warning.sum())}")
            for idx in g.index[bad]:
                issues.append({"source_file": source_file,
                               "source_row_number": g.at[idx, "source_row_number"],
                               "column": col, "reason": RULES[col]})

    pd.DataFrame(reports).to_csv(out / "column_validation_report.csv", index=False)
    pd.DataFrame(issues, columns=["source_file", "source_row_number", "column", "reason"]).to_csv(
        out / "validation_issues.csv", index=False)

    missing = [c for c in DUPLICATE_FIELDS if c not in df.columns]
    if missing:
        raise ValueError(f"Cannot perform complete duplicate detection; missing columns: {missing}")
    # Same raw-field comparison used by the team's Task 2 classification.
    dup = df.duplicated(subset=DUPLICATE_FIELDS, keep=False)
    duplicates = df.loc[dup, ["source_file", "source_row_number"]].copy()
    duplicates["reason"] = "Exact duplicate group: all 18 transaction fields match"
    duplicates.to_csv(out / "duplicate_rows.csv", index=False)

    # Detect explicit test markers without exporting private row contents.
    pattern = r"\b(?:test|dummy|sample|xxx)\b"
    candidates = [c for c in TEXT_FIELDS if c in df.columns]
    test_mask = df[candidates].fillna("").astype(str).apply(
        lambda col: col.str.contains(pattern, case=False, regex=True)).any(axis=1)
    test_rows = df.loc[test_mask, ["source_file", "source_row_number"]].copy()
    test_rows["reason"] = "Explicit test/dummy/sample/xxx marker found"
    test_rows.to_csv(out / "test_rows.csv", index=False)

    print(f"\nValidation complete: {len(df)} rows, {df['source_file'].nunique()} files")
    print(f"Duplicate candidate rows: {len(duplicates)}")
    print(f"Test candidate rows: {len(test_rows)}")
    print(f"Reports saved in: {out}")
    failed_checks = sum(
        row["status"] in {"FAIL", "MISSING_COLUMN"}
        for row in reports
    )

    print(f"Failed column checks: {failed_checks}")

    if failed_checks or not duplicates.empty or not test_rows.empty:
        print(
            "VALIDATION FAILED: Review the generated "
            "reports before continuing."
        )
        return 1

    print("VALIDATION PASSED")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())