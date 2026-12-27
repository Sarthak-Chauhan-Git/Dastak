import numpy as np
import pandas as pd

from src.dastak.features.preprocessing import (
    build_preprocessor,
    mark_missing_item_totals,
)


def with_calendar(frame):
    return frame.assign(approval_hour_sin=0.0, approval_hour_cos=1.0,
                        approval_weekday_sin=0.0, approval_weekday_cos=1.0)


def test_training_statistics_are_reused_for_later_data():
    train = with_calendar(pd.DataFrame({"approval_lag_hours": [1.0, 3.0, np.nan, 5.0],
                                        "late": [0, 1, 0, 0], "order_id": ["a", "b", "c", "d"]}))
    later = with_calendar(pd.DataFrame({"approval_lag_hours": [100.0, np.nan], "late": [1, 1]}))
    pipeline = build_preprocessor()
    transformed = pipeline.fit_transform(train)
    numeric = pipeline.named_steps["features"].named_transformers_["numeric"]
    imputer = numeric.named_steps["impute"]
    scaler = numeric.named_steps["scale"]
    assert transformed.shape == (4, 6)
    assert imputer.statistics_[0] == 3.0
    before = scaler.mean_.copy()
    result = pipeline.transform(later)
    np.testing.assert_allclose(scaler.mean_, before)
    assert result[1, 0] == 0
    assert result.shape == (2, 6)


def test_item_features_are_opt_in_and_missing_totals_are_preserved():
    data = with_calendar(pd.DataFrame({"approval_lag_hours": [1.0, 2.0], "item_count": [0, 2],
                                        "total_price": [0.0, 50.0], "total_freight": [0.0, 5.0]}))
    marked = mark_missing_item_totals(data)
    assert pd.isna(marked.loc[0, "total_price"])
    assert data.loc[0, "total_price"] == 0
    assert build_preprocessor().fit_transform(data).shape == (2, 5)
    assert build_preprocessor(include_item_features=True).fit_transform(data).shape == (2, 10)


def test_all_missing_feature_remains_present():
    train = with_calendar(pd.DataFrame({"approval_lag_hours": [np.nan, np.nan]}))
    pipeline = build_preprocessor()
    result = pipeline.fit_transform(train)
    assert result.shape == (2, 6)
    assert np.isfinite(result).all()
    later = with_calendar(pd.DataFrame({"approval_lag_hours": [2.0]}))
    assert np.isfinite(pipeline.transform(later)).all()
