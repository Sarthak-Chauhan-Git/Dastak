import pandas as pd
import pytest

from src.dastak.analysis.training_eda import outlier_summary, prepare_training


def sample():
    return pd.DataFrame({
        "order_id": ["A", "B"],
        "order_approved_at": ["2018-03-01 12:00", "2018-03-02 12:00"],
        "order_purchase_timestamp": ["2018-03-01 10:00", "2018-03-02 11:00"],
        "item_count": [2, 0], "total_price": [100, 0],
        "total_freight": [12, 0], "late": [1, 0],
    })


def test_prepare_preserves_missing_item_totals():
    result = prepare_training(sample())
    assert result.approval_lag_hours.tolist() == [2, 1]
    assert pd.isna(result.loc[1, "total_price"])
    assert pd.isna(result.loc[1, "total_freight"])
    assert "order_id" not in result


def test_rejects_duplicate_ids_and_future_approvals():
    data = sample()
    data.loc[1, "order_id"] = "A"
    with pytest.raises(ValueError, match="unique IDs"):
        prepare_training(data)
    data = sample()
    data.loc[1, "order_approved_at"] = "2018-04-01 00:00"
    with pytest.raises(ValueError, match="training approvals"):
        prepare_training(data)


def test_outlier_summary_does_not_remove_values():
    data = pd.DataFrame({col: [1, 1, 1, 1, 100] for col in
                         ["approval_lag_hours", "item_count", "total_price", "total_freight"]})
    result = outlier_summary(data)
    assert result.loc["total_price", "flagged"] == 1
    assert len(data) == 5
