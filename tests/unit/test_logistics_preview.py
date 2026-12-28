import numpy as np
import pytest

from dashboard.logistics_preview import (
    haversine_km,
    preview_order,
    rank_preview,
    score_preview,
    zip_prefix,
)


def example():
    return {
        "order_reference": "A", "order_purchase_timestamp": "2018-04-20T10:00:00",
        "order_approved_at": "2018-04-20T12:00:00",
        "order_estimated_delivery_date": "2018-04-27",
        "seller_zip": "01001", "customer_zip": "20040",
        "seller_state": "SP", "customer_state": "RJ",
    }


def test_distance_and_preview_features():
    coords = {1001: (-23.55, -46.63), 20040: (-22.90, -43.20)}
    raw, display = preview_order(example(), coords)
    assert zip_prefix("01001-000") == 1001
    assert haversine_km(coords[1001], coords[1001]) == 0
    assert 300 < raw["mean_item_distance_km"] < 400
    assert raw["cross_state_fraction"] == 1 and display["Promise days"] == 7
    with pytest.raises(ValueError):
        zip_prefix("bad")


def test_missing_coordinates_and_invalid_order():
    raw, display = preview_order(example(), {})
    assert np.isnan(raw["mean_item_distance_km"])
    assert display["Location coverage"] == "Missing ZIP coordinates"
    row = example() | {"order_approved_at": "2018-04-19T12:00:00"}
    with pytest.raises(ValueError, match="precede"):
        preview_order(row, {})


def test_batch_scoring_and_daily_ranking():
    class Model:
        def predict_proba(self, frame):
            return np.tile([0.8, 0.2], (len(frame), 1))

    rows, errors = score_preview(Model(), [(2, example()), (3, example())], {})
    assert len(rows) == 1 and len(errors) == 1
    ranked = rank_preview(rows, capacity=1)
    assert ranked.iloc[0]["Rank"] == 1 and ranked.iloc[0]["Review"] == "For review"
