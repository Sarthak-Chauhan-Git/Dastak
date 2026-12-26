"""Validate Olist order/item CSVs and optionally append them in one transaction.

Run from the repository root with PYTHONPATH=src and
python -m dastak.data.load_orders [--data-dir data/raw] [--load].
Without --load, only CSV parsing is performed. Existing keys are never replaced.
"""

import argparse
import csv
import os
import sys
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path

import psycopg
from dotenv import dotenv_values
from psycopg import sql

ORDER_COLUMNS = (
    "order_id", "customer_id", "order_status", "order_purchase_timestamp",
    "order_approved_at", "order_delivered_carrier_date",
    "order_delivered_customer_date", "order_estimated_delivery_date",
)
ITEM_COLUMNS = (
    "order_id", "order_item_id", "product_id", "seller_id",
    "shipping_limit_date", "price", "freight_value",
)
TABLES = (
    ("orders", "olist_orders_dataset.csv", ORDER_COLUMNS),
    ("order_items", "olist_order_items_dataset.csv", ITEM_COLUMNS),
)
REQUIRED = {
    "order_id", "customer_id", "order_status", "order_purchase_timestamp",
    "order_item_id", "product_id", "seller_id", "price", "freight_value",
}
TIMESTAMPS = {
    "order_purchase_timestamp", "order_approved_at", "order_delivered_carrier_date",
    "order_delivered_customer_date", "order_estimated_delivery_date", "shipping_limit_date",
}


class CSVValidationError(ValueError):
    """A source file does not match the expected schema or value format."""


def parse_value(column, value):
    """Parse a source value without silently rounding money or changing timezones."""
    value = value.strip()
    if not value:
        if column in REQUIRED:
            raise ValueError("required value missing")
        return None
    if column in TIMESTAMPS:
        result = datetime.fromisoformat(value)
        if result.tzinfo is not None:
            raise ValueError("timezone offsets are unsupported")
        return result
    if column == "order_item_id":
        result = int(value)
        if not 0 < result <= 2147483647:
            raise ValueError("invalid item number")
        return result
    if column in {"price", "freight_value"}:
        result = Decimal(value)
        if not result.is_finite() or not 0 <= result < Decimal(10000000000):
            raise ValueError("invalid monetary value")
        if result != result.quantize(Decimal("0.01")):
            raise ValueError("more than two decimal places")
        return result
    return value


def read_rows(path: Path, columns):
    """Yield tuples in database column order, with safe file/line errors."""
    with path.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source, strict=True)
        headers = reader.fieldnames or []
        if len(headers) != len(set(headers)) or not set(columns).issubset(headers):
            raise CSVValidationError(f"{path.name}: missing or duplicate headers")
        try:
            for row in reader:
                if None in row or any(row[col] is None for col in columns):
                    raise CSVValidationError(f"{path.name}:{reader.line_num}: malformed row")
                values = []
                for col in columns:
                    try:
                        values.append(parse_value(col, row[col]))
                    except (ValueError, InvalidOperation):
                        raise CSVValidationError(
                            f"{path.name}:{reader.line_num}: invalid {col}"
                        ) from None
                yield tuple(values)
        except csv.Error:
            raise CSVValidationError(f"{path.name}:{reader.line_num}: invalid CSV") from None


def validate_files(data_dir: Path):
    """Check CSV structure and values without connecting to PostgreSQL."""
    return {table: sum(1 for _ in read_rows(data_dir / filename, columns))
            for table, filename, columns in TABLES}


def load_files(conn, data_dir: Path, schema="dastak"):
    """Append both files atomically. A failure rolls back both COPY operations.

    Uses a savepoint when the caller already has an open transaction.
    """
    counts = {}
    with conn.transaction(), conn.cursor() as cursor:
        for table, filename, columns in TABLES:
            statement = sql.SQL("COPY {} ({}) FROM STDIN").format(
                sql.Identifier(schema, table),
                sql.SQL(", ").join(map(sql.Identifier, columns)),
            )
            count = 0
            with cursor.copy(statement) as copy:
                for row in read_rows(data_dir / filename, columns):
                    copy.write_row(row)
                    count += 1
            counts[table] = count
    return counts


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=Path("data/raw"))
    parser.add_argument("--load", action="store_true", help="Append to the configured database")
    args = parser.parse_args(argv)
    try:
        if args.load:
            url = os.environ.get("DATABASE_URL") or dotenv_values(".env").get("DATABASE_URL")
            if not url:
                print("DATABASE_URL is not configured", file=sys.stderr)
                return 1
            url = url.replace("postgresql+psycopg://", "postgresql://", 1)
            with psycopg.connect(url, connect_timeout=5) as conn:
                counts = load_files(conn, args.data_dir)
        else:
            counts = validate_files(args.data_dir)
    except CSVValidationError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    except (OSError, UnicodeError, psycopg.Error, ValueError) as exc:
        # Database errors can include row contents or connection details.
        print(f"Loader failed: {type(exc).__name__}", file=sys.stderr)
        return 1
    print("Loaded" if args.load else "Validated CSV values", counts)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
