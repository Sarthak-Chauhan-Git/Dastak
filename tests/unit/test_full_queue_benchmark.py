import pandas as pd
import pytest
from sklearn.dummy import DummyClassifier

from src.dastak.evaluation.full_queue import evaluate_full_queue
from src.dastak.full_queue_benchmark import run_full_queue_benchmark, split_full_queue


def test_unknown_orders_consume_slots():
    orders = pd.DataFrame({
        "order_id": ["a", "b", "c", "d"],
        "order_approved_at": ["2020-01-01"] * 4,
        "late": [None, 1, 1, 0],
    })
    result = evaluate_full_queue(orders, [0.9, 0.8, 0.7, 0.1], daily_capacity=2)
    assert result["reviewed_unknown"] == 1
    assert result["observed_yield"] == 0.5
    assert result["conditional_precision"] == 1
    assert result["conditional_recall"] == 0.5
    assert result["outcome_coverage"] == 0.75


def test_missing_outcomes_and_invalid_scores():
    orders = pd.DataFrame({"order_id": ["a"], "order_approved_at": ["2020-01-01"],
                           "late": [None]})
    result = evaluate_full_queue(orders, [0.5])
    assert result["conditional_recall"] is None
    assert result["conditional_precision"] is None
    assert result["known_brier"] is None
    assert result["known_average_precision"] is None
    with pytest.raises(ValueError):
        evaluate_full_queue(orders, [float("nan")])
    orders["late"] = 2
    with pytest.raises(ValueError):
        evaluate_full_queue(orders, [0.5])


def development_data():
    return pd.DataFrame({
        "order_id": ["a", "b", "c", "d"],
        "order_approved_at": ["2018-02-01", "2018-03-01", "2018-04-01", "2018-04-01"],
        "order_purchase_timestamp": ["2018-02-01", "2018-02-28", "2018-03-31", "2018-04-01"],
        "order_estimated_delivery_date": ["2018-02-10", "2018-03-10", "2018-04-10", "2018-04-12"],
        "cohort": ["train", "train", "validation", "validation"],
        "late": [0, 1, 1, None],
    })


def test_benchmark_keeps_unlabelled_validation():
    table, parameters = run_full_queue_benchmark(
        development_data(), daily_capacity=1, candidates={"constant": DummyClassifier(strategy="prior")}
    )
    assert table.iloc[0].orders == 2
    assert table.iloc[0].known_outcomes == 1
    assert table.iloc[0].reviewed == 1
    assert "constant" in parameters


def test_split_rejects_holdout_and_unlabelled_training():
    data = development_data()
    data.loc[0, "late"] = None
    with pytest.raises(ValueError):
        split_full_queue(data)
    data = development_data()
    data.loc[3, "order_approved_at"] = "2018-06-01"
    with pytest.raises(ValueError):
        split_full_queue(data)
