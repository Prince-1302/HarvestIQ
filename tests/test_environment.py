
import duckdb
import pandas as pd
import pandera.pandas as pa


def test_duckdb():
    result = duckdb.sql("SELECT 1 + 1").fetchall()
    assert result == [(2,)]


def test_pandas():
    df = pd.DataFrame({
        "commodity": ["Paddy", "Wheat"],
        "quantity": [100, 200]
    })

    assert len(df) == 2
    assert "commodity" in df.columns


def test_pandera():
    schema = pa.DataFrameSchema({
        "quantity": pa.Column(int)
    })

    df = pd.DataFrame({
        "quantity": [100, 200]
    })

    validated = schema.validate(df)

    assert len(validated) == 2
