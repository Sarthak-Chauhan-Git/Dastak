"""Single-seller logistics preview inputs and queue calculations."""

from math import asin, cos, isfinite, radians, sin, sqrt

import numpy as np
import pandas as pd

from dastak.features.training_pipeline import RAW_COLUMNS

STATES = (
    "AC", "AL", "AP", "AM", "BA", "CE", "DF", "ES", "GO", "MA", "MT", "MS", "MG",
    "PA", "PB", "PR", "PE", "PI", "RJ", "RN", "RS", "RO", "RR", "SC", "SP", "SE", "TO",
)
PREVIEW_COLUMNS = (
    "order_reference", "order_purchase_timestamp", "order_approved_at",
    "order_estimated_delivery_date", "seller_zip", "customer_zip", "seller_state", "customer_state",
)


def zip_prefix(value):
    value = str(value).strip().replace("-", "")
    if not value.isdigit() or len(value) not in (5, 8):
        raise ValueError("ZIP must contain 5 or 8 digits.")
    return int(value[:5])


def haversine_km(a, b):
    lat1, lon1, lat2, lon2 = map(radians, (*a, *b))
    h = sin((lat2 - lat1) / 2) ** 2 + cos(lat1) * cos(lat2) * sin((lon2 - lon1) / 2) ** 2
    return 12742 * asin(sqrt(min(1.0, max(0.0, h))))


def read_zip_coordinates(path):
    cols = ["geolocation_zip_code_prefix", "geolocation_lat", "geolocation_lng"]
    geo = pd.read_csv(path, usecols=cols)
    geo = geo.loc[geo.geolocation_lat.between(-90, 90) & geo.geolocation_lng.between(-180, 180)]
    medians = geo.groupby(cols[0])[cols[1:]].median()
    return {int(k): (float(row.iloc[0]), float(row.iloc[1])) for k, row in medians.iterrows()}


def preview_order(row, coordinates):
    from datetime import datetime

    values = {c: str(row.get(c) or "").strip() for c in PREVIEW_COLUMNS}
    if not values["order_reference"]:
        raise ValueError("Order reference is required.")
    try:
        purchased, approved, promised = (
            datetime.fromisoformat(values[c]) for c in PREVIEW_COLUMNS[1:4]
        )
    except ValueError:
        raise ValueError("Use ISO dates and timestamps.") from None
    if any(t.tzinfo is not None for t in (purchased, approved, promised)):
        raise ValueError("Use source-local timestamps without timezone offsets.")
    if approved < purchased:
        raise ValueError("Approval cannot precede purchase.")
    seller = values["seller_state"].upper()
    customer = values["customer_state"].upper()
    if seller not in STATES or customer not in STATES:
        raise ValueError("Select valid Brazilian seller and customer states.")
    origin = coordinates.get(zip_prefix(values["seller_zip"]))
    destination = coordinates.get(zip_prefix(values["customer_zip"]))
    distance = haversine_km(origin, destination) if origin and destination else np.nan
    raw = dict.fromkeys(RAW_COLUMNS, np.nan)
    raw.update({
        "order_id": values["order_reference"],
        "order_purchase_timestamp": purchased,
        "order_approved_at": approved,
        "order_estimated_delivery_date": promised,
        "customer_state": customer,
        "mean_item_distance_km": distance, "max_distance_km": distance,
        "distance_coverage": float(isfinite(distance)),
        "cross_state_fraction": float(seller != customer),
    })
    display = {
        "Order": values["order_reference"], "Approved": approved.date().isoformat(),
        "Customer state": customer, "Seller state": seller,
        "Distance km": round(distance, 1) if isfinite(distance) else None,
        "Promise days": (promised.date() - approved.date()).days,
        "Location coverage": "Mapped" if isfinite(distance) else "Missing ZIP coordinates",
    }
    return raw, display


def score_preview(model, rows, coordinates):
    """Batch score valid single-seller rows, retaining row-level errors."""
    inputs, display, errors, seen = [], [], [], set()
    for line, row in rows:
        try:
            raw, info = preview_order(row, coordinates)
            if raw["order_id"] in seen:
                raise ValueError("Duplicate order reference in upload.")
            seen.add(raw["order_id"])
            inputs.append(raw)
            display.append(info)
        except (ValueError, TypeError) as exc:
            errors.append((line, str(exc)))
    if inputs:
        scores = model.predict_proba(pd.DataFrame(inputs, columns=RAW_COLUMNS))[:, 1]
        for info, score in zip(display, scores, strict=True):
            if not np.isfinite(score) or not 0 <= score <= 1:
                raise ValueError("Model returned an invalid score.")
            info["Score"] = float(score)
    return display, errors


def rank_preview(orders, capacity):
    if capacity < 1:
        raise ValueError("Capacity must be positive.")
    if not orders:
        return pd.DataFrame()
    frame = pd.DataFrame(orders).sort_values(
        ["Approved", "Score", "Order"], ascending=[False, False, True],
    )
    frame["Rank"] = frame.groupby("Approved", sort=False).cumcount() + 1
    frame["Review"] = np.where(frame["Rank"] <= capacity, "For review", "Outside budget")
    return frame
