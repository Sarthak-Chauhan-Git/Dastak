import pandas as pd
import pytest

from src.dastak.analysis.label_maturity import classify_maturity, summarize


def test_maturity_cutoffs_and_class_retention():
    raw = pd.DataFrame({
        "order_id": ["A", "B", "C", "D", "E"],
        "order_approved_at": ["2018-03-01", "2018-03-20", "2018-04-01", "2018-05-01", "2018-05-02"],
        "order_delivered_customer_date": ["2018-03-10", "2018-04-01", "2018-04-05", "2018-06-02", None],
        "late": [0, 1, 1, 0, None],
    })
    classified = classify_maturity(raw)
    assert classified.mature.tolist() == [True, False, True, False, False]
    summary = summarize(classified)
    assert summary.loc["train", "late_retained"] == 0
    assert summary.loc["validation", "unknown"] == 1
    assert summary.loc["validation", "mature_late_rate"] == 1


def test_rejects_test_period_and_inconsistent_known_label():
    raw = pd.DataFrame({"order_id": ["A"], "order_approved_at": ["2018-06-01"],
                        "order_delivered_customer_date": ["2018-06-05"], "late": [1]})
    with pytest.raises(ValueError, match="development-period"):
        classify_maturity(raw)
    raw.loc[0, "order_approved_at"] = "2018-05-01"
    raw.loc[0, "order_delivered_customer_date"] = None
    with pytest.raises(ValueError, match="delivery timestamps"):
        classify_maturity(raw)
