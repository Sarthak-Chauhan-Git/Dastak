import numpy as np
import pandas as pd
import pytest
from sklearn.base import clone
from sklearn.linear_model import LogisticRegression

from src.dastak.data.prepare_training_pipeline import (
    prepare_profiles,
    split_development,
    walk_forward_folds,
)
from src.dastak.features.logistics import CATEGORICAL, SNAPSHOT_NUMERIC
from src.dastak.features.training_pipeline import (
    RAW_COLUMNS,
    SKEWED,
    LogisticsFeatures,
    UpperQuantileClipper,
    make_training_pipeline,
)


def orders():
    frame = pd.DataFrame({
        "order_id": ["a", "b", "c", "d"],
        "order_purchase_timestamp": ["2018-01-01 09:00"] * 4,
        "order_approved_at": ["2018-01-01 10:00"] * 3 + ["2018-04-01 10:00"],
        "order_estimated_delivery_date": ["2018-01-05"] * 4,
        "customer_state": ["SP", "RJ", "SP", "UNSEEN"],
        "primary_category": ["book", None, "book", "new"],
        "cohort": ["train", "train", "train", "validation"],
        "late": [0, 1, None, None],
        "label_available_at": ["2018-01-03", "2018-02-03", None, None],
        "order_delivered_customer_date": ["2099-01-01"] * 4,
    })
    for col in SNAPSHOT_NUMERIC:
        frame[col] = [1.0, 2.0, 3.0, 100000.0]
    frame["distance_coverage"] = [1.0, 0.5, 1.0, 1.0]
    frame["cross_state_fraction"] = [0.0, 1.0, 0.0, 1.0]
    return frame


def test_split_excludes_targets_and_unknown_training_labels():
    train, train_meta, val, val_meta = split_development(orders())
    assert tuple(train.columns) == RAW_COLUMNS
    assert len(train) == 2 and len(val) == 1
    assert train_meta.late.tolist() == [0, 1] and val_meta.late.isna().all()
    assert not set(CATEGORICAL) - set(train.columns)
    assert "late" not in train and "order_delivered_customer_date" not in val


def test_split_rejects_future_and_duplicate_orders():
    frame = orders()
    frame.loc[3, "order_approved_at"] = "2018-06-01"
    with pytest.raises(ValueError, match="outside development"):
        split_development(frame)
    with pytest.raises(ValueError, match="Duplicate"):
        split_development(pd.concat([orders(), orders().iloc[[0]]]))


def test_clipping_uses_training_bounds_and_keeps_rows():
    clipper = UpperQuantileClipper(quantile=0.5).fit([[1.0], [3.0]])
    result = clipper.transform([[100.0], [np.nan]])
    assert clipper.upper_[0] == 2
    assert result[0].tolist() == [2, 1]
    assert np.isnan(result[1, 0]) and result[1, 1] == 0


def test_invalid_values_are_marked_and_future_columns_ignored():
    frame = orders()
    frame.loc[0, "total_weight_g"] = -5
    frame.loc[0, "distance_coverage"] = 2
    features = LogisticsFeatures().fit_transform(frame)
    assert features.loc[0, "invalid_numeric_count"] == 2
    assert np.isnan(features.loc[0, "total_weight_g"])
    assert np.isnan(features.loc[0, "distance_coverage"])
    frame["late"] = 999
    pd.testing.assert_frame_equal(features, LogisticsFeatures().fit_transform(frame))


def test_profiles_fit_only_on_train_and_are_cloneable():
    train, _, val, _, profiles = prepare_profiles(orders())
    scaled, x_train, x_val = profiles["scaled"]
    tree, tree_train, tree_val = profiles["tree"]
    assert x_train.shape[0] == tree_train.shape[0] == len(train)
    assert x_val.shape[0] == tree_val.shape[0] == len(val)
    clipper = scaled.named_steps["preprocess"].named_transformers_["skewed"].named_steps["clip"]
    assert clipper.upper_[SKEWED.index("total_price")] < 3
    assert "scale" not in tree.named_steps["preprocess"].named_transformers_["skewed"].named_steps
    assert np.isfinite(x_val.to_numpy()).all()
    candidate = clone(make_training_pipeline(LogisticRegression(), profile="scaled"))
    candidate.fit(train, [0, 1])
    assert candidate.predict_proba(val).shape == (1, 2)


def test_walk_forward_excludes_labels_not_yet_available():
    frame = orders()
    frame.loc[1, "label_available_at"] = "2018-04-02"
    train, queue, mature = next(walk_forward_folds(frame, [("2018-04-01", "2018-06-01")]))
    assert train.tolist() == [0]
    assert queue.tolist() == [3]
    assert mature.tolist() == []


def test_rejects_immature_training_label():
    frame = orders()
    frame.loc[1, "label_available_at"] = "2018-04-02"
    with pytest.raises(ValueError, match="not mature"):
        split_development(frame)


def test_unclipped_pipeline_is_available_for_ablation():
    pipeline = make_training_pipeline(profile="tree", quantile=None)
    pipeline.fit(orders().iloc[:2])
    steps = pipeline.named_steps["preprocess"].named_transformers_["skewed"].named_steps
    assert "clip" not in steps
    assert np.isfinite(pipeline.transform(orders().iloc[[3]])).all()


def test_scaled_pipeline_caps_extreme_counts_and_preserves_binary_flags():
    train = orders().iloc[:3].copy()
    train.loc[train.index[0], ["total_weight_g", "total_volume_cm3"]] = np.nan
    pipeline = make_training_pipeline(LogisticRegression(), profile="scaled")
    pipeline.fit(train, [0, 1, 0])

    scoring = orders().iloc[[3]].copy()
    scoring["item_count"] = 52
    scoring[["total_weight_g", "total_volume_cm3"]] = np.nan
    features = pipeline.named_steps["features"].transform(scoring)
    preprocessor = pipeline.named_steps["preprocess"]
    transformed = preprocessor.transform(features)
    names = preprocessor.get_feature_names_out().tolist()

    count_index = names.index("skewed__item_count")
    capped_index = names.index("skewed__item_count_capped")
    weight_missing_index = names.index("skewed__missingindicator_total_weight_g")
    volume_missing_index = names.index("skewed__missingindicator_total_volume_cm3")
    clipper = preprocessor.named_transformers_["skewed"].named_steps["clip"]
    scaler = preprocessor.named_transformers_["skewed"].named_steps["scale"].scaler_
    count_position = SKEWED.index("item_count")
    capped_count = clipper.upper_[count_position]

    assert transformed[0, capped_index] == 1
    assert transformed[0, count_index] == pytest.approx(
        (capped_count - scaler.mean_[count_position]) / scaler.scale_[count_position]
    )
    assert transformed[0, weight_missing_index] == 1
    assert transformed[0, volume_missing_index] == 1
