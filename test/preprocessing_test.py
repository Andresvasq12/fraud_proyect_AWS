import pandas as pd
import pytest

from model.src.features import DateOffsetTransformer, TopOutgoingAccountCalculator
from model.src.find_alert_account import find_alert_account


def test_date_offset_transformer_converts_offsets_to_normalized_dates():
    data = pd.DataFrame(
        {
            "offset_days": [0, 1, -1, 10],
            "amount": [100, 200, 300, 400],
        }
    )

    transformer = DateOffsetTransformer(
        variables="offset_days",
        base_date="2026-01-01",
        unit="D",
    )

    transformed = transformer.fit(data).transform(data)

    expected_dates = pd.to_datetime(
        ["2026-01-01", "2026-01-02", "2025-12-31", "2026-01-11"]
    )

    pd.testing.assert_series_equal(
        transformed["offset_days"],
        pd.Series(expected_dates, name="offset_days"),
    )


def test_date_offset_transformer_does_not_mutate_input_dataframe():
    data = pd.DataFrame({"offset_days": [2, 3]})
    original = data.copy(deep=True)

    transformer = DateOffsetTransformer(variables=["offset_days"])
    _ = transformer.transform(data)

    pd.testing.assert_frame_equal(data, original)


def test_top_outgoing_account_calculator_returns_most_frequent_account():
    data = pd.DataFrame(
        {
            "source_account": ["A1", "A2", "A1", "A3", "A1", "A2"],
            "amount": [10, 20, 30, 40, 50, 60],
        }
    )

    calculator = TopOutgoingAccountCalculator(account_col="source_account")
    calculator.fit(data)

    assert calculator.get_top_accounts() == ["A1"]


def test_find_alert_account_returns_top_sender_account_from_pipeline():
    data = pd.DataFrame(
        {
            "TX_ID": [1, 2, 3, 4, 5],
            "RECEIVER_ACCOUNT_ID": ["R1", "R2", "R3", "R4", "R5"],
            "TX_AMOUNT": [100.0, 50.0, 70.0, 20.0, 90.0],
            "TIMESTAMP": [0, 1, 2, 3, 4],
            "SENDER_ACCOUNT_ID": ["A1", "A2", "A1", "A3", "A1"],
        }
    )

    top_account = find_alert_account(data)

    assert top_account == ["A1"]


def test_find_alert_account_raises_when_required_columns_are_missing():
    data = pd.DataFrame(
        {
            "TX_ID": [1, 2],
            "TX_AMOUNT": [100.0, 50.0],
            "TIMESTAMP": [0, 1],

            "SENDER_ACCOUNT_ID": ["A1", "A2"],
        }
    )

    with pytest.raises(ValueError, match="Faltan columnas requeridas"):
        find_alert_account(data)
