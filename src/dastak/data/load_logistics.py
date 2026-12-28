"""Load a versioned local logistics snapshot without replacing existing tables."""

import argparse
import csv
import hashlib
import os
import sys
from pathlib import Path
from urllib.parse import urlsplit

import psycopg
from dotenv import dotenv_values
from psycopg import sql

from .load_orders import TABLES, read_rows

ROOT = Path(__file__).resolve().parents[3]
SOURCES = {
    "customers": ("olist_customers_dataset.csv", (
        "customer_id", "customer_unique_id", "customer_zip_code_prefix",
        "customer_city", "customer_state",
    )),
    "sellers": ("olist_sellers_dataset.csv", (
        "seller_id", "seller_zip_code_prefix", "seller_city", "seller_state",
    )),
    "geolocation": ("olist_geolocation_dataset.csv", (
        "geolocation_zip_code_prefix", "geolocation_lat", "geolocation_lng",
        "geolocation_city", "geolocation_state",
    )),
    "products": ("olist_products_dataset.csv", (
        "product_id", "product_category_name", "product_name_lenght",
        "product_description_lenght", "product_photos_qty", "product_weight_g",
        "product_length_cm", "product_height_cm", "product_width_cm",
    )),
    "category_translation": ("product_category_name_translation.csv", (
        "product_category_name", "product_category_name_english",
    )),
}


def local_database_url():
    url = os.environ.get("DATABASE_URL") or dotenv_values(ROOT / ".env").get("DATABASE_URL") or ""
    url = url.replace("postgresql+psycopg://", "postgresql://", 1)
    if urlsplit(url).hostname not in {"localhost", "127.0.0.1", "::1"}:
        raise ValueError("A local PostgreSQL connection is required")
    return url


def source_hashes(data_dir):
    names = [name for name, _ in SOURCES.values()] + [name for _, name, _ in TABLES]
    result = {}
    for name in names:
        with (data_dir / name).open("rb") as f:
            result[name] = hashlib.file_digest(f, "sha256").hexdigest()
    return result


def verify_existing_orders(conn, data_dir):
    """Reject a snapshot if existing order/item values differ from the CSVs."""
    for table, filename, columns in TABLES:
        query = sql.SQL("SELECT {} FROM {}").format(
            sql.SQL(", ").join(map(sql.Identifier, columns)),
            sql.Identifier("dastak", table),
        )
        with conn.cursor() as cur:
            cur.execute(query)
            actual = set(cur.fetchall())
        expected = set(read_rows(data_dir / filename, columns))
        if actual != expected:
            raise ValueError(f"Existing {table} differs from source; no changes made")


def load_snapshot(conn, data_dir):
    hashes = source_hashes(data_dir)
    verify_existing_orders(conn, data_dir)
    exists = conn.execute("SELECT to_regnamespace('dastak_logistics') IS NOT NULL").fetchone()[0]
    if exists:
        # Never replace an existing schema. Only accept a complete matching snapshot.
        manifest = dict(conn.execute(
            "SELECT filename, sha256 FROM dastak_logistics.source_manifest"
        ).fetchall())
        if manifest != hashes:
            raise ValueError("Existing logistics snapshot differs; refusing to overwrite")
        counts = {}
        for table, (filename, _) in SOURCES.items():
            count = conn.execute(sql.SQL("SELECT count(*) FROM {}").format(
                sql.Identifier("dastak_logistics", table)
            )).fetchone()[0]
            recorded = conn.execute(
                "SELECT row_count FROM dastak_logistics.source_manifest WHERE filename = %s",
                (filename,),
            ).fetchone()[0]
            if count != recorded:
                raise ValueError("Existing logistics snapshot has changed")
            counts[table] = count
        return counts
    conn.execute((ROOT / "sql/07_logistics_schema.sql").read_text(encoding="utf-8"))
    counts = {}
    for table, (filename, columns) in SOURCES.items():
        path = data_dir / filename
        with path.open(encoding="utf-8-sig", newline="") as f:
            if tuple(next(csv.reader(f))) != columns:
                raise ValueError(f"Unexpected header in {filename}")
        statement = sql.SQL("COPY {} ({}) FROM STDIN WITH (FORMAT CSV, HEADER true)").format(
            sql.Identifier("dastak_logistics", table),
            sql.SQL(", ").join(map(sql.Identifier, columns)),
        )
        with conn.cursor() as cur, cur.copy(statement) as copy, path.open("rb") as f:
            while block := f.read(1024 * 1024):
                copy.write(block)
        count = conn.execute(sql.SQL("SELECT count(*) FROM {}").format(
            sql.Identifier("dastak_logistics", table)
        )).fetchone()[0]
        counts[table] = count
        conn.execute(
            "INSERT INTO dastak_logistics.source_manifest VALUES (%s, %s, %s)",
            (filename, hashes[filename], count),
        )
    for table, filename, _ in TABLES:
        count = conn.execute(sql.SQL("SELECT count(*) FROM {}").format(
            sql.Identifier("dastak", table)
        )).fetchone()[0]
        conn.execute("INSERT INTO dastak_logistics.source_manifest VALUES (%s, %s, %s)",
                     (filename, hashes[filename], count))
    for query in (
        """SELECT count(*) FROM dastak.orders o LEFT JOIN dastak_logistics.customers c
           USING (customer_id) WHERE c.customer_id IS NULL""",
        """SELECT count(*) FROM dastak.order_items i
           LEFT JOIN dastak_logistics.sellers s USING (seller_id)
           LEFT JOIN dastak_logistics.products p USING (product_id)
           WHERE s.seller_id IS NULL OR p.product_id IS NULL""",
    ):
        if conn.execute(query).fetchone()[0]:
            raise ValueError("Snapshot contains unmatched order references")
    conn.execute((ROOT / "sql/08_logistics_features.sql").read_text(encoding="utf-8"))
    return counts


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=ROOT / "data/raw")
    parser.add_argument("--load", action="store_true", help="Create the local snapshot")
    args = parser.parse_args(argv)
    if not args.load:
        print("Pass --load to create the additive local snapshot.")
        return 0
    try:
        with psycopg.connect(local_database_url(), connect_timeout=5) as conn:
            conn.execute("SELECT pg_advisory_xact_lock(1039001)")
            counts = load_snapshot(conn, args.data_dir)
        print("Logistics snapshot ready:", counts)
        return 0
    except (OSError, ValueError, psycopg.Error, csv.Error) as exc:
        print(f"Snapshot load failed: {type(exc).__name__}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
