import numpy as np
import pandas as pd
import pytest

from src.dastak.diagnose_logistics import (
    GROUPS,
    ablation_pipeline,
    calibration_experiment,
    daily_yield_difference,
)
from src.dastak.features.logistics import SNAPSHOT_NUMERIC


def test_ablation_excludes_unselected_columns():
    pipeline = ablation_pipeline(GROUPS["time_customer"])
    columns = [c for _, _, block in pipeline.named_steps["preprocess"].transformers for c in block]
    assert "customer_state" in columns
    assert "mean_item_distance_km" not in columns
    assert "total_weight_g" not in columns


def test_ablation_pipeline_fits_selected_numeric_subset():
    frame = pd.DataFrame({
        "order_id": ["a", "b", "c", "d"],
        "order_purchase_timestamp": ["2018-01-01 09:00"] * 4,
        "order_approved_at": ["2018-01-01 10:00"] * 4,
        "order_estimated_delivery_date": ["2018-01-05"] * 4,
        "customer_state": ["SP", "RJ", "SP", "RJ"],
        "primary_category": ["book", "book", "toy", "toy"],
    })
    for column in SNAPSHOT_NUMERIC:
        frame[column] = [1.0, 2.0, 3.0, 4.0]
    pipeline = ablation_pipeline(GROUPS["time_customer"])

    pipeline.fit(frame, [0, 1, 0, 1])

    assert pipeline.predict_proba(frame).shape == (4, 2)


def test_paired_bootstrap_identical_scores():
    meta = pd.DataFrame({
        "order_id": ["a", "b", "c"],
        "order_approved_at": ["2018-04-01"] * 3,
        "late": [0, 1, None],
    })
    result = daily_yield_difference(meta, [0.1, 0.9, 0.3], [0.1, 0.9, 0.3], repeats=20)
    assert result["yield_difference"] == 0
    assert result["bootstrap_95_interval"] == [0, 0]


def test_calibration_requires_mature_april_labels():
    meta = pd.DataFrame({
        "order_id": ["a", "b", "c"],
        "order_approved_at": ["2018-04-01", "2018-04-02", "2018-05-01"],
        "label_available_at": ["2018-05-02", "2018-05-03", "2018-05-10"],
        "late": [0, 1, 0],
    })
    with pytest.raises(ValueError, match="Insufficient mature"):
        calibration_experiment(meta, np.array([0.1, 0.8, 0.2]))
