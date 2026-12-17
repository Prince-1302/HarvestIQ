
import duckdb
import pandas as pd
import pandera.pandas as pa
import pytest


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
        "quantity": pa.Column(
            int,
            checks=pa.Check.ge(0)
        )
    })

    df = pd.DataFrame({
        "quantity": [100, 200]
    })

    validated = schema.validate(df)

    assert len(validated) == 2


def test_pandera_rejects_invalid_data():
    schema = pa.DataFrameSchema({
        "quantity": pa.Column(
            int,
            checks=pa.Check.ge(0)
        )
    })

    invalid_df = pd.DataFrame({
        "quantity": [100, -50]
    })

    with pytest.raises(pa.errors.SchemaError):
        schema.validate(invalid_df)
