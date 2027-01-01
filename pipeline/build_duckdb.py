"""Build clean DuckDB analytical tables and views from sql/*.sql in order."""

from pathlib import Path
import duckdb

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "data" / "harvestiq.duckdb"
SQL_DIR = ROOT / "sql"

STAGING_CANDIDATES = [
    ROOT / "data" / "stg_client_rows.parquet",
    ROOT / "data" / "stg_client_rows.csv",
]

MARKET_DATA_TABLES = {
    "fact_public_market_all_ludhiana": ROOT / "Week3_Market_Data" / "data" / "processed" / "all_ludhiana_market_prices.csv",
    "fact_public_market_khanna": ROOT / "Week3_Market_Data" / "outputs" / "khanna_market_prices.csv",
    "fact_public_market_ludhiana_ref": ROOT / "Week3_Market_Data" / "outputs" / "ludhiana_reference_prices.csv",
    "audit_market_data_coverage": ROOT / "Week3_Market_Data" / "outputs" / "market_data_coverage_summary.csv",
}


def load_market_data_tables(con: duckdb.DuckDBPyConnection) -> None:
    """Load public market price CSVs added in PR #6 (Week3_Market_Data) into DuckDB."""
    for table_name, csv_path in MARKET_DATA_TABLES.items():
        if csv_path.exists():
            print(f"[build_duckdb] Loading {table_name} from {csv_path.relative_to(ROOT)} ...")
            con.execute(
                f"CREATE OR REPLACE TABLE {table_name} AS "
                f"SELECT * FROM read_csv_auto('{csv_path.as_posix()}')"
            )


def ensure_staging_table(con: duckdb.DuckDBPyConnection) -> None:
    """Create stg_client_rows from local file if present, else create empty schema."""
    for path in STAGING_CANDIDATES:
        if path.exists():
            print(f"[build_duckdb] Loading stg_client_rows from {path.relative_to(ROOT)} ...")
            reader = "read_parquet" if path.suffix == ".parquet" else "read_csv_auto"
            con.execute(
                f"CREATE OR REPLACE TABLE stg_client_rows AS "
                f"SELECT * FROM {reader}('{path.as_posix()}')"
            )
            return

    print("[build_duckdb] No local raw client file found; creating empty stg_client_rows schema.")
    con.execute(
        """
        CREATE OR REPLACE TABLE stg_client_rows (
            source_file VARCHAR,
            source_row_no INTEGER,
            transaction_date VARCHAR,
            tx_type VARCHAR,
            buyer_type VARCHAR,
            crop VARCHAR,
            variety VARCHAR,
            market VARCHAR,
            quantity_raw DOUBLE,
            unit_raw VARCHAR,
            rate VARCHAR,
            amount VARCHAR,
            commission_raw VARCHAR,
            moisture VARCHAR,
            pay_date VARCHAR,
            remarks VARCHAR,
            farmer_code VARCHAR,
            disposition VARCHAR
        );
        """
    )


def build_clean_tables() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    sql_files = sorted(SQL_DIR.glob("*.sql"))
    if not sql_files:
        raise FileNotFoundError(f"No SQL files found in {SQL_DIR}")

    con = duckdb.connect(str(DB_PATH))
    try:
        load_market_data_tables(con)
        ensure_staging_table(con)
        for sql_file in sql_files:
            print(f"[build_duckdb] Executing {sql_file.name} ...")
            con.execute(sql_file.read_text(encoding="utf-8"))
        tables = con.execute("SHOW TABLES").fetchall()
        print("[build_duckdb] Done. Available tables/views:")
        for (name,) in tables:
            print(f"  - {name}")
    finally:
        con.close()


if __name__ == "__main__":
    build_clean_tables()