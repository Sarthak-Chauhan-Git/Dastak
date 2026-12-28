import numpy as np
import pandas as pd
import pytest

from dashboard.unified_orders import (
    HEADER_COLUMNS,
    ITEM_COLUMNS,
    build_order,
    group_csv,
    normalize_orders,
    score_orders,
)


def header():
    return {
        "order_reference": "A", "order_purchase_timestamp": "2018-04-20T10:00:00",
        "order_approved_at": "2018-04-20T12:00:00",
        "order_estimated_delivery_date": "2018-04-27",
        "customer_zip": "20040", "customer_state": "RJ", "area": "Rio",
    }


def item(**changes):
    return {
        "seller_reference": "S1", "seller_zip": "01001", "seller_state": "SP",
        "quantity": 2, "category": "books", "unit_price": 10, "unit_freight": 2,
        "unit_weight_g": 100, "length_cm": 2, "width_cm": 3, "height_cm": 4,
        **changes,
    }


def test_multi_seller_aggregation_matches_order_grain():
    coords = {1001: (-23.55, -46.63), 20040: (-22.90, -43.20)}
    raw, display = build_order(header(), [
        item(), item(seller_reference="S2", seller_zip="20040", seller_state="RJ",
                     quantity=1, category="games"),
    ], coords)
    assert raw["item_count"] == 3 and raw["seller_count"] == 2
    assert raw["total_price"] == 30 and raw["total_freight"] == 6
    assert raw["total_weight_g"] == 300 and raw["total_volume_cm3"] == 72
    assert raw["cross_state_fraction"] == pytest.approx(2 / 3)
    assert raw["mean_item_distance_km"] == pytest.approx(2 * raw["max_distance_km"] / 3)
    assert raw["primary_category"] == "books" and display["Area"] == "Rio"


def test_missing_totals_and_invalid_seller_are_handled():
    raw, _ = build_order(header(), [item(unit_weight_g=None)], {})
    assert np.isnan(raw["total_weight_g"]) and raw["distance_coverage"] == 0
    with pytest.raises(ValueError, match="one location"):
        build_order(header(), [item(), item(seller_zip="20040")], {})
    with pytest.raises(ValueError, match="positive whole"):
        build_order(header(), [item(quantity=1.5)], {})


def test_itemized_csv_grouping_and_batch_scoring():
    frame = pd.DataFrame([{**header(), **item()}, {**header(), **item(quantity=1)}])
    orders, errors = group_csv(frame)
    assert len(orders) == 1 and len(orders[0][1]) == 2 and not errors
    normalized, errors = normalize_orders(orders, {})
    assert len(normalized) == 1 and not errors

    class Model:
        def predict_proba(self, values):
            return np.tile([0.8, 0.2], (len(values), 1))

    assert score_orders(Model(), normalized)[0]["Score"] == 0.2
    assert set(HEADER_COLUMNS).issubset(frame)
    assert set(ITEM_COLUMNS).issubset(frame)


def test_partial_zip_coverage_counts_units_and_explains_missing_coordinates():
    orders = [item(seller_zip="20020", quantity=52),
              item(seller_reference="S2", seller_zip="20552", quantity=6)]
    order = header() | {"customer_zip": "20020"}
    raw, display = build_order(order, orders, {20020: (-22.9, -43.2)})
    assert display["Location coverage"] == "52/58 items mapped"
    assert "20552" in display["Missing coordinates"]
    assert raw["distance_coverage"] == pytest.approx(52 / 58)
    assert display["Distance km"] == 0
    _, missing = build_order(order, orders, {})
    assert "Customer ZIP 20020" in missing["Missing coordinates"]
    assert missing["Distance km"] is None
