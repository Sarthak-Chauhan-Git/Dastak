import pandas as pd
import pytest

from src.dastak import sensitivity


def development_rows():
    return pd.DataFrame({
        "order_id": ["A", "B", "C", "D"],
        "cohort": ["train", "train", "validation", "validation"],
        "order_approved_at": ["2018-02-01", "2018-03-20", "2018-04-01", "2018-05-20"],
        "order_delivered_customer_date": ["2018-02-05", "2018-03-25", "2018-04-05", "2018-05-25"],
        "late": [1, 0, 0, 1],
    })


def test_fixed_subset_requires_complete_window_and_valid_delivery():
    data = development_rows()
    fixed = sensitivity.fixed_followup_subset(data, 30)
    assert fixed.order_id.tolist() == ["A", "C"]
    data.loc[0, "order_delivered_customer_date"] = "2018-01-31"
    assert sensitivity.fixed_followup_subset(data, 30).order_id.tolist() == ["C"]
    with pytest.raises(ValueError, match="positive"):
        sensitivity.fixed_followup_subset(data, 0)


def test_shared_validation_uses_original_training(monkeypatch):
    seen = []
    def fake_benchmark(data, **kwargs):
        seen.append(data.order_id.tolist())
        assert kwargs["include_promised_lead"]
        return pd.DataFrame({"model": ["logistic"]}), {}
    monkeypatch.setattr(sensitivity, "benchmark_models", fake_benchmark)
    table, _ = sensitivity.run_sensitivity(development_rows())
    assert seen == [["A", "B", "C", "D"], ["A", "B", "C"], ["A", "C"]]
    assert table.policy.tolist() == ["original", "original_train_fixed_validation", "fixed"]
