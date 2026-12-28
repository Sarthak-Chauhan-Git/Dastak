"""Normalize itemized orders for the local logistics model workspace."""

from collections import Counter
from math import isfinite

import numpy as np
import pandas as pd

from dashboard.logistics_preview import (
    PREVIEW_COLUMNS,
    STATES,
    preview_order,
    zip_prefix,
)
from dastak.features.training_pipeline import RAW_COLUMNS

HEADER_COLUMNS = (
    "order_reference", "order_purchase_timestamp", "order_approved_at",
    "order_estimated_delivery_date", "customer_zip", "customer_state",
)
ITEM_COLUMNS = (
    "seller_reference", "seller_zip", "seller_state", "quantity", "category",
    "unit_price", "unit_freight", "unit_weight_g", "length_cm", "width_cm", "height_cm",
)
UNIFIED_COLUMNS = (*HEADER_COLUMNS, *ITEM_COLUMNS)


def text_value(value):
    return "" if value is None or pd.isna(value) else str(value).strip()


def optional_number(value, name):
    if value is None or pd.isna(value) or str(value).strip() == "":
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        raise ValueError(f"{name} must be a nonnegative number.") from None
    if not isfinite(number) or number < 0:
        raise ValueError(f"{name} must be a nonnegative number.")
    return number


def build_order(header, items, coordinates):
    """Aggregate item rows to the same order grain used by the SQL feature view."""
    if not items:
        raise ValueError("Add at least one item.")
    details, sellers, categories = [], {}, Counter()
    for item in items:
        seller = text_value(item.get("seller_reference"))
        if not seller:
            raise ValueError("Each item needs a seller reference.")
        location = (zip_prefix(item.get("seller_zip")), text_value(item.get("seller_state")).upper())
        if location[1] not in STATES:
            raise ValueError("Select a valid seller state.")
        if seller in sellers and sellers[seller] != location:
            raise ValueError("A seller reference must have one location per order.")
        sellers[seller] = location
        qty = optional_number(item.get("quantity"), "Quantity")
        if qty is None or qty < 1 or not qty.is_integer():
            raise ValueError("Quantity must be a positive whole number.")
        single = {**header, "seller_zip": item.get("seller_zip"), "seller_state": location[1]}
        raw, display = preview_order(single, coordinates)
        nums = {c: optional_number(item.get(c), c) for c in ITEM_COLUMNS[5:]}
        category = text_value(item.get("category"))
        if category:
            categories[category] += int(qty)
        details.append((int(qty), raw, nums, category, display))

    count = sum(qty for qty, *_ in details)
    raw = dict(details[0][1])
    mapped = [(qty, row["mean_item_distance_km"]) for qty, row, *_ in details
              if isfinite(row["mean_item_distance_km"])]
    mapped_count = sum(qty for qty, _ in mapped)

    def total(name):
        values = [(qty, nums[name]) for qty, _, nums, *_ in details]
        return sum(qty * v for qty, v in values) if all(v is not None for _, v in values) else np.nan

    volumes = [(qty, [nums[c] for c in ("length_cm", "width_cm", "height_cm")])
               for qty, _, nums, *_ in details]
    volume = (sum(qty * dims[0] * dims[1] * dims[2] for qty, dims in volumes)
              if all(all(v is not None for v in dims) for _, dims in volumes) else np.nan)
    raw.update({
        "item_count": count, "seller_count": len(sellers),
        "total_price": total("unit_price"), "total_freight": total("unit_freight"),
        "total_weight_g": total("unit_weight_g"), "total_volume_cm3": volume,
        "category_count": len(categories),
        "primary_category": min(categories, key=lambda c: (-categories[c], c)) if categories else np.nan,
        "mean_item_distance_km": sum(qty * d for qty, d in mapped) / mapped_count
        if mapped_count else np.nan,
        "max_distance_km": max(d for _, d in mapped) if mapped_count else np.nan,
        "distance_coverage": mapped_count / count,
        "cross_state_fraction": sum(qty * row["cross_state_fraction"] for qty, row, *_ in details) / count,
    })
    customer_zip = zip_prefix(header["customer_zip"])
    missing = sorted({prefix for prefix, _ in sellers.values() if prefix not in coordinates})
    if customer_zip not in coordinates:
        reason = f"Customer ZIP {customer_zip:05d} has no coordinates."
    elif missing:
        prefixes = ", ".join(f"{prefix:05d}" for prefix in missing[:3])
        extra = f" +{len(missing) - 3} more" if len(missing) > 3 else ""
        reason = f"No coordinates for seller ZIP {prefixes}{extra}."
    else:
        reason = ""
    display = {
        "Missing coordinates": reason,
        "Order": raw["order_id"], "Approved": details[0][4]["Approved"],
        "Customer state": raw["customer_state"], "Items": count, "Sellers": len(sellers),
        "Area": text_value(header.get("area")) or raw["customer_state"],
        "Distance km": round(raw["mean_item_distance_km"], 1) if mapped_count else None,
        "Promise days": details[0][4]["Promise days"],
        "Location coverage": f"{mapped_count}/{count} items mapped",
    }
    return raw, display


def group_csv(frame):
    """Group a flat item-level CSV, accepting the previous single-seller template."""
    if not set(PREVIEW_COLUMNS).issubset(frame.columns) and not set(UNIFIED_COLUMNS).issubset(frame.columns):
        raise ValueError("Use the itemized template or the previous single-seller template.")
    frame = frame.fillna("")
    if not set(UNIFIED_COLUMNS).issubset(frame.columns):
        if any(c in frame.columns for c in ITEM_COLUMNS if c not in PREVIEW_COLUMNS):
            raise ValueError("Itemized CSV is missing columns. Use the unified template.")
        frame = frame.assign(seller_reference="Seller-1", quantity="1")
    orders, errors = [], []
    for ref, rows in frame.groupby("order_reference", sort=False, dropna=False):
        if any(rows[c].nunique(dropna=False) != 1 for c in HEADER_COLUMNS):
            errors.append((str(ref), "Order header differs between item rows."))
            continue
        header_columns = [*HEADER_COLUMNS, *(["area"] if "area" in rows else [])]
        if "area" in rows and rows.area.nunique(dropna=False) != 1:
            errors.append((str(ref), "Area differs between item rows."))
            continue
        orders.append((rows.iloc[0][header_columns].to_dict(),
                       rows[list(ITEM_COLUMNS)].to_dict("records") if set(ITEM_COLUMNS).issubset(rows)
                       else rows.to_dict("records")))
    return orders, errors


def normalize_orders(orders, coordinates):
    normalized, errors, seen = [], [], set()
    for header, items in orders:
        ref = str(header.get("order_reference") or "").strip()
        try:
            if ref in seen:
                raise ValueError("Duplicate order reference.")
            raw, display = build_order(header, items, coordinates)
            seen.add(ref)
            normalized.append({"raw": {c: raw[c] for c in RAW_COLUMNS}, "display": display})
        except (ValueError, TypeError) as exc:
            errors.append((ref or "Unnamed", str(exc)))
    return normalized, errors


def score_orders(model, orders, *, time_only=False):
    if not orders:
        return []
    frame = pd.DataFrame([o["raw"] for o in orders], columns=RAW_COLUMNS)
    if time_only:
        frame = frame[["order_approved_at", "order_purchase_timestamp",
                       "order_estimated_delivery_date"]]
    scores = model.predict_proba(frame)[:, 1]
    if not np.isfinite(scores).all() or ((scores < 0) | (scores > 1)).any():
        raise ValueError("Model returned invalid scores.")
    return [
        {**order["display"], "Score": float(score),
         "Class at 0.5": "Late" if score >= 0.5 else "On time"}
        for order, score in zip(orders, scores, strict=True)
    ]
