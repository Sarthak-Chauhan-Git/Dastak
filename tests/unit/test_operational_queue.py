import pandas as pd
import pytest

from src.dastak.evaluation.queue import select_daily_reviews


def test_daily_selection_uses_all_orders_and_breaks_ties():
    orders = pd.DataFrame({
        "order_id": ["b", "a", "c", "d"],
        "order_approved_at": ["2020-01-01 10:00", "2020-01-01 12:00",
                              "2020-01-01 13:00", "2020-01-02 09:00"],
        "risk_score": [0.8, 0.8, 0.9, 0.1],
        "late": [1, 1, None, 0],
    })
    selected = select_daily_reviews(orders, daily_capacity=2)
    assert selected.order_id.tolist() == ["c", "a", "d"]
    assert "approval_day" not in orders


@pytest.mark.parametrize("capacity", [0, -1, 1.5])
def test_invalid_capacity(capacity):
    with pytest.raises(ValueError):
        select_daily_reviews(pd.DataFrame(), daily_capacity=capacity)


@pytest.mark.parametrize("changes", [
    {"order_id": ["a", "a"]},
    {"order_approved_at": ["2020-01-01", None]},
    {"risk_score": [0.2, float("nan")]},
    {"risk_score": [0.2, 1.1]},
])
def test_invalid_queue_inputs(changes):
    data = {"order_id": ["a", "b"], "order_approved_at": ["2020-01-01"] * 2,
            "risk_score": [0.2, 0.3]}
    data.update(changes)
    with pytest.raises(ValueError):
        select_daily_reviews(pd.DataFrame(data))
