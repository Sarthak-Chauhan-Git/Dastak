import numpy as np
import pandas as pd
import pytest

from src.dastak.features.engineering import (
    APPROVAL_FEATURES,
    build_approval_features,
    build_extended_approval_features,
)
from src.dastak.features.preprocessing import build_preprocessor


def test_calendar_features_are_cyclic_and_only_use_timestamps():
    orders = pd.DataFrame({
        "order_approved_at": ["2018-03-04 23:59:00", "2018-03-05 00:01:00"],
        "order_purchase_timestamp": ["2018-03-04 22:59:00", "2018-03-04 23:01:00"],
        "late": [1, 0],
    }, index=[4, 9])
    features = build_approval_features(orders)
    assert tuple(features.columns) == APPROVAL_FEATURES
    assert features.index.tolist() == [4, 9]
    np.testing.assert_allclose(features.approval_lag_hours, [1, 1])
    assert abs(features.loc[4, "approval_hour_sin"] - features.loc[9, "approval_hour_sin"]) < 0.02
    assert build_preprocessor().fit_transform(features).shape == (2, 5)


def test_missing_purchase_is_imputable_but_approval_is_required():
    orders = pd.DataFrame({"order_approved_at": ["2018-03-05"],
                           "order_purchase_timestamp": [None]})
    assert pd.isna(build_approval_features(orders).approval_lag_hours.iloc[0])
    orders.loc[0, "order_approved_at"] = None
    with pytest.raises(ValueError, match="Approval timestamps"):
        build_approval_features(orders)


def test_rejects_negative_lag_and_timezone_offsets():
    orders = pd.DataFrame({"order_approved_at": ["2018-03-05 10:00"],
                           "order_purchase_timestamp": ["2018-03-05 11:00"]})
    with pytest.raises(ValueError, match="precede purchase"):
        build_approval_features(orders)
    orders.loc[0, "order_approved_at"] = "2018-03-05T10:00:00+00:00"
    with pytest.raises(ValueError, match="timezone-naive"):
        build_approval_features(orders)


def test_promised_lead_uses_calendar_dates_and_preserves_missing():
    orders = pd.DataFrame({
        "order_approved_at": ["2018-03-05 15:00", "2018-03-06 12:00", "2018-03-07 10:00"],
        "order_purchase_timestamp": ["2018-03-05 14:00", "2018-03-06 11:00", "2018-03-07 09:00"],
        "order_estimated_delivery_date": ["2018-03-08 00:00", None, "2018-03-06 00:00"],
    })
    features = build_extended_approval_features(orders)
    assert features.promised_lead_days.iloc[0] == 3
    assert pd.isna(features.promised_lead_days.iloc[1])
    assert features.promised_lead_days.iloc[2] == -1
