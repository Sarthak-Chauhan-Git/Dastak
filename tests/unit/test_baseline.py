import numpy as np
import pandas as pd
import pytest

from src.dastak.evaluation.metrics import evaluate_predictions
from src.dastak.train import split_development, train_baselines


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


def test_baselines_train_and_predict_from_timestamps():
    data = development_data()
    model, metrics, count = train_baselines(data, daily_capacity=1)
    assert count == 3
    assert set(metrics) == {"constant", "logistic"}
    assert metrics["logistic"]["reviewed"] == 2
    assert metrics["constant"]["average_precision"] == pytest.approx(1 / 3)
    probabilities = model.predict_proba(data.iloc[3:][["order_approved_at", "order_purchase_timestamp"]])
    assert probabilities.shape == (3, 2)
    np.testing.assert_allclose(probabilities.sum(axis=1), 1)


def test_split_rejects_test_rows_and_duplicate_ids():
    data = development_data()
    data.loc[0, "cohort"] = "test"
    with pytest.raises(ValueError, match="development cohorts"):
        split_development(data)
    data = development_data()
    data.loc[1, "order_id"] = "A"
    with pytest.raises(ValueError, match="unique IDs"):
        split_development(data)


def test_capacity_ties_are_deterministic():
    result = evaluate_predictions([1, 0, 1], [0.2, 0.2, 0.1], ["B", "A", "C"],
                                  ["2018-04-01"] * 3, daily_capacity=1)
    assert result["reviewed"] == 1
    assert result["capacity_recall"] == 0
    with pytest.raises(ValueError, match="positive"):
        evaluate_predictions([0, 1], [0.1, 0.9], ["A", "B"], ["2018-04-01"] * 2, daily_capacity=0)
