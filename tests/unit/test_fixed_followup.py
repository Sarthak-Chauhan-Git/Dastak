import pandas as pd
import pytest

from src.dastak.analysis.fixed_followup import audit_windows


def test_fixed_followup_boundaries_and_censoring():
    raw = pd.DataFrame({
        "order_id": ["A", "B", "C", "D", "E", "F"],
        "order_approved_at": ["2018-03-01"] * 4 + ["2018-03-25", "2018-04-01"],
        "order_delivered_customer_date": ["2018-03-10", "2018-03-15", None,
                                          "2018-02-28", "2018-03-26", "2018-04-03"],
        "late": [1, 0, None, 0, 1, 0],
    })
    result = audit_windows(raw, (14,)).set_index("cohort")
    train = result.loc["train"]
    assert train.complete_followup == 4
    assert train.incomplete_followup == 1
    assert train.observed_label == 1
    assert train.unknown_label == 1
    assert train.delivery_after_window == 1
    assert train.invalid_delivery == 1
    assert train.observed_late == 1
    assert result.loc["validation", "observed_label"] == 1


def test_fixed_followup_rejects_test_period_and_invalid_horizon():
    raw = pd.DataFrame({"order_id": ["A"], "order_approved_at": ["2018-06-01"],
                        "order_delivered_customer_date": ["2018-06-02"], "late": [0]})
    with pytest.raises(ValueError, match="development-period"):
        audit_windows(raw)
    raw.loc[0, "order_approved_at"] = "2018-05-01"
    with pytest.raises(ValueError, match="positive integer"):
        audit_windows(raw, (0,))
