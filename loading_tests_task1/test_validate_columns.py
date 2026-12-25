import pandas as pd

from pipeline.validate_columns import (
    parse_date,
    numeric,
    valid_percentage,
)


def test_parse_valid_date():
    assert parse_date("15/12/2025") == pd.Timestamp(
        "2025-12-15"
    )


def test_parse_invalid_date():
    assert parse_date("32/12/2025") is None


def test_parse_empty_date():
    assert parse_date("") is None


def test_numeric_valid_values():
    result = numeric(pd.Series(["100", "25.5", "0"]))

    assert result.iloc[0] == 100
    assert result.iloc[1] == 25.5
    assert result.iloc[2] == 0


def test_numeric_invalid_values():
    result = numeric(pd.Series(["abc", "", "12x"]))

    assert result.isna().all()


def test_valid_percentage():
    result = valid_percentage(
        pd.Series(["0", "25%", "100"])
    )

    assert result.all()


def test_invalid_percentage():
    result = valid_percentage(
        pd.Series(["-1", "101", "abc"])
    )

    assert not result.any()


def test_moisture_accepts_ok():
    result = valid_percentage(
        pd.Series(["ok", "15%", "80"]),
        allow_ok=True,
    )

    assert result.all()


def test_percentage_rejects_ok_by_default():
    result = valid_percentage(
        pd.Series(["ok"]),
        allow_ok=False,
    )

    assert not result.iloc[0]