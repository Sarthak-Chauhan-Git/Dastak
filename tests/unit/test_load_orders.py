import csv
from datetime import datetime
from decimal import Decimal

import pytest

from src.dastak.data.load_orders import (
    ITEM_COLUMNS,
    ORDER_COLUMNS,
    CSVValidationError,
    parse_value,
    read_rows,
    validate_files,
)


def write_csv(path, columns, rows):
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(columns)
        writer.writerows(rows)


def test_values_are_typed_and_optional_timestamps_are_null():
    assert parse_value("price", "12.30") == Decimal("12.30")
    assert parse_value("order_item_id", "2") == 2
    assert parse_value("order_approved_at", "") is None
    assert parse_value("order_approved_at", "2025-01-01 10:00:00") == datetime(2025, 1, 1, 10)


@pytest.mark.parametrize(("column", "value"), [
    ("order_id", ""), ("price", "NaN"), ("price", "-1"), ("price", "1.001"),
    ("order_item_id", "0"), ("order_item_id", "1.5"),
    ("order_approved_at", "2025-01-01T10:00:00+00:00"),
])
def test_invalid_values_rejected(column, value):
    with pytest.raises(ValueError):
        parse_value(column, value)


def test_mapping_uses_names_not_column_positions(tmp_path):
    path = tmp_path / "items.csv"
    write_csv(path, ["price", "order_id"], [["12.30", "A"]])
    assert list(read_rows(path, ("order_id", "price"))) == [("A", Decimal("12.30"))]


def test_missing_header_and_invalid_row_have_safe_errors(tmp_path):
    path = tmp_path / "items.csv"
    write_csv(path, ["order_id"], [["A"]])
    with pytest.raises(CSVValidationError, match="missing or duplicate headers"):
        list(read_rows(path, ("order_id", "price")))
    write_csv(path, ["order_id", "price"], [["A", "invalid-private-value"]])
    with pytest.raises(CSVValidationError, match="items.csv:2: invalid price") as error:
        list(read_rows(path, ("order_id", "price")))
    assert "invalid-private-value" not in str(error.value)


def test_validate_both_files_without_database(tmp_path):
    write_csv(tmp_path / "olist_orders_dataset.csv", ORDER_COLUMNS, [
        ["A", "customer", "delivered", "2025-01-01", "", "", "", "2025-01-05"],
    ])
    write_csv(tmp_path / "olist_order_items_dataset.csv", ITEM_COLUMNS, [
        ["A", "1", "product", "seller", "", "12.30", "2"],
    ])
    assert validate_files(tmp_path) == {"orders": 1, "order_items": 1}
