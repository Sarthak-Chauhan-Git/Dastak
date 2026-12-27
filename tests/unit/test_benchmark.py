import json

import pandas as pd
import pytest
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression

from src.dastak.benchmark import benchmark_models, make_candidates


def development_data():
    return pd.DataFrame({
        "order_id": ["A", "B", "C", "D", "E", "F"],
        "order_approved_at": pd.to_datetime([
            "2018-03-01 10:00", "2018-03-02 11:00", "2018-03-03 12:00",
            "2018-04-01 10:00", "2018-04-02 11:00", "2018-04-02 12:00",
        ]),
        "order_purchase_timestamp": pd.to_datetime([
            "2018-03-01 09:00", "2018-03-02 09:00", "2018-03-03 09:00",
            "2018-04-01 09:00", "2018-04-02 09:00", "2018-04-02 09:00",
        ]),
        "late": [0, 1, 0, 0, 1, 0],
        "cohort": ["train", "train", "train", "validation", "validation", "validation"],
    })


def test_benchmark_scores_candidates_on_validation():
    table, params = benchmark_models(development_data(), daily_capacity=1, candidates={
        "constant": DummyClassifier(strategy="prior"), "logistic": LogisticRegression(),
    })
    assert set(table.model) == {"constant", "logistic"}
    assert (table.orders == 3).all()
    assert (table.reviewed == 2).all()
    assert (table.fit_seconds >= 0).all()
    assert table.capacity_recall.is_monotonic_decreasing
    assert set(params) == {"constant", "logistic"}
    json.dumps(params)


def test_candidates_and_capacity_guard():
    candidates = make_candidates()
    assert set(candidates) == {"constant", "logistic", "decision_tree", "random_forest",
                               "hist_gradient_boosting"}
    json.dumps({name: model.get_params(deep=False) for name, model in candidates.items()})
    with pytest.raises(ValueError, match="positive"):
        benchmark_models(development_data(), daily_capacity=0)


def test_extended_features_are_opt_in():
    data = development_data().assign(order_estimated_delivery_date="2018-04-10")
    table, _ = benchmark_models(data, daily_capacity=1, include_promised_lead=True,
                                candidates={"logistic": LogisticRegression()})
    assert table.model.tolist() == ["logistic"]
