import numpy as np
import pandas as pd
import pytest

from src.dastak.features.logistics import (
    CATEGORICAL,
    NUMERIC,
    SNAPSHOT_NUMERIC,
    build_logistics_features,
    build_logistics_preprocessor,
)
from src.dastak.features.training_pipeline import SKEWED, make_training_pipeline


def sample_orders():
    frame = pd.DataFrame({
        "order_id": ["a", "b", "c"],
        "order_purchase_timestamp": ["2018-01-01 09:00"] * 3,
        "order_approved_at": ["2018-01-01 10:00"] * 3,
        "order_estimated_delivery_date": ["2018-01-05"] * 3,
        "customer_state": ["SP", "RJ", "NEW"],
        "primary_category": ["book", None, "new_category"],
        "cohort": ["train", "train", "validation"],
        "late": [0, 1, None],
        "order_delivered_customer_date": ["2099-01-01"] * 3,
    })
    for col in SNAPSHOT_NUMERIC:
        frame[col] = [1.0, 2.0, 1000.0]
    return frame


def test_feature_allowlist_and_invalid_lag():
    frame = sample_orders()
    frame.loc[0, "order_purchase_timestamp"] = "2018-01-02"
    features = build_logistics_features(frame)
    assert tuple(features.columns) == (*NUMERIC, *CATEGORICAL)
    assert "late" not in features and "order_id" not in features
    assert features.loc[0, "approval_lag_invalid"] == 1
    assert np.isnan(features.loc[0, "approval_lag_hours"])
    assert features.loc[1, "promised_lead_days"] == 4
    with pytest.raises(ValueError, match="one row per order"):
        build_logistics_features(pd.concat([frame, frame.iloc[[0]]]))


def test_preprocessing_fits_train_only_and_keeps_unknown_validation_labels():
    frame = sample_orders()
    pipeline = make_training_pipeline(quantile=None)
    train = pipeline.fit_transform(frame.iloc[:2])
    validation = pipeline.transform(frame.iloc[2:])
    assert train.shape[0] == 2 and validation.shape[0] == 1
    assert frame.iloc[2:].late.isna().all()
    assert np.isfinite(validation).all()
    scaler = (
        pipeline.named_steps["preprocess"].named_transformers_["skewed"]
        .named_steps["scale"].scaler_
    )
    assert scaler.mean_[SKEWED.index("item_count")] == 1.5
    assert train.shape[1] == validation.shape[1]


def test_unfitted_preprocessor_handles_missing_and_unseen_categories():
    features = build_logistics_features(sample_orders())
    transformer = build_logistics_preprocessor()
    transformer.fit(features.iloc[:2])
    assert np.isfinite(transformer.transform(features.iloc[2:])).all()
