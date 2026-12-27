import pandas as pd
import pytest

from src.dastak.calibration_analysis import run_diagnostics
from src.dastak.evaluation.calibration import calibration_diagnostics


def test_calibration_uses_known_outcomes_and_full_queue():
    orders = pd.DataFrame({
        "order_id": ["a", "b", "c", "d"],
        "order_approved_at": ["2018-04-01"] * 4,
        "order_estimated_delivery_date": ["2018-04-05", "2018-04-12", None, "2018-04-25"],
        "late": [None, 1, 0, 1],
    }, index=[10, 11, 12, 13])
    overall, bins, slices = calibration_diagnostics(orders, [0.8, 0.6, 0.1, 0.02], daily_capacity=2)
    assert overall["known"] == 3
    assert overall["reviewed"] == 2
    assert overall["reviewed_late"] == 1
    assert overall["missed_known_late"] == 1
    assert overall["threshold_tp"] == 1
    assert overall["threshold_fn"] == 1
    assert overall["threshold_fp"] == 0
    assert bins.known.sum() == 3
    assert slices.loc[slices.dimension == "lead_days", "reviewed"].sum() == 2
    assert "missing" in slices.slice.tolist()


def test_unknown_only_and_invalid_inputs():
    orders = pd.DataFrame({"order_id": ["a"], "order_approved_at": ["2018-04-01"],
                           "order_estimated_delivery_date": [None], "late": [None]})
    overall, _, _ = calibration_diagnostics(orders, [0.1])
    assert overall["brier"] is None
    assert overall["conditional_recall"] is None
    with pytest.raises(ValueError):
        calibration_diagnostics(orders, [float("nan")])
    with pytest.raises(ValueError):
        calibration_diagnostics(orders, [0.1, 0.2])


def test_models_fit_on_train_and_report_validation():
    data = pd.DataFrame({
        "order_id": ["a", "b", "c", "d"],
        "order_approved_at": ["2018-02-01", "2018-03-01", "2018-04-01", "2018-04-02"],
        "order_purchase_timestamp": ["2018-02-01", "2018-02-28", "2018-03-31", "2018-04-01"],
        "order_estimated_delivery_date": ["2018-02-10", "2018-03-10", "2018-04-10", "2018-04-12"],
        "cohort": ["train", "train", "validation", "validation"], "late": [0, 1, 1, None],
    })
    overall, bins, slices = run_diagnostics(data)
    assert set(overall.model) == {"logistic", "constant"}
    assert (overall.orders == 2).all()
    assert (overall.known == 1).all()
    assert set(bins.model) == set(slices.model) == {"logistic", "constant"}
