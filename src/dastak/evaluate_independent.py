"""Evaluate the fixed geography preview on a separately supplied dataset.

The provenance declaration is an attestation, not proof of independence.
"""

import argparse
import hashlib
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from .data.prepare_training_pipeline import pipeline_source_hashes
from .evaluation.full_queue import evaluate_full_queue
from .features.logistics import SNAPSHOT_NUMERIC
from .features.training_pipeline import RAW_COLUMNS
from .models.frozen import load_frozen_model

ROOT = Path(__file__).resolve().parents[2]
GEO_DIR = ROOT / "artifacts/experiments/logistics_das042_final"
V1_DIR = ROOT / "artifacts/models/dastak_logistic_v1"
FIRST_UNSEEN_DATE = pd.Timestamp("2018-10-01")
EVIDENCE_FIELDS = ("time", "promise", "customer_location", "seller_assignment", "geocoding", "labels")


def sha256(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def validate_provenance(provenance):
    for key in ("dataset_id", "source_description"):
        if not isinstance(provenance.get(key), str) or not provenance[key].strip():
            raise ValueError(f"Provenance requires {key}")
    if provenance.get("independent_of_development") is not True:
        raise ValueError("Independent-of-development attestation is required")
    evidence = provenance.get("feature_evidence", {})
    if not isinstance(evidence, dict) or any(
        not isinstance(evidence.get(key), str) or not evidence[key].strip()
        for key in EVIDENCE_FIELDS
    ):
        raise ValueError("Document point-in-time evidence for every feature and label group")
    cutoff = pd.Timestamp(provenance.get("observation_cutoff"))
    if pd.isna(cutoff) or cutoff.tzinfo is not None or cutoff <= FIRST_UNSEEN_DATE:
        raise ValueError("A timezone-naive observation cutoff after development is required")
    return cutoff


def timestamps(values, name):
    parsed = pd.to_datetime(values, format="mixed", errors="raise")
    if not pd.api.types.is_datetime64_dtype(parsed.dtype):
        raise ValueError(f"{name} must contain timezone-naive timestamps")
    return parsed


def validate_dataset(frame, seen_ids, provenance):
    """Return separated model inputs and evaluation metadata in matching order."""
    cutoff = validate_provenance(provenance)
    required = {*RAW_COLUMNS, "late", "label_available_at"}
    if set(frame.columns) != required or frame.empty:
        raise ValueError("Expected exactly the documented input and outcome columns")
    data = frame.reset_index(drop=True).copy()
    ids = data.order_id.astype("string").str.strip()
    if ids.isna().any() or ids.eq("").any() or ids.duplicated().any():
        raise ValueError("Order IDs must be present and unique")
    if ids.isin(set(map(str, seen_ids))).any():
        raise ValueError("Dataset overlaps the original Olist orders")
    data["order_id"] = ids.astype(str)
    for col in ("order_purchase_timestamp", "order_approved_at",
                "order_estimated_delivery_date", "label_available_at"):
        data[col] = timestamps(data[col], col)
    approved = data.order_approved_at
    if approved.isna().any() or (approved < FIRST_UNSEEN_DATE).any() or (approved >= cutoff).any():
        raise ValueError("Approvals must fall after development and before observation cutoff")
    if (data.order_purchase_timestamp > approved).any():
        raise ValueError("Purchase cannot follow approval")
    data["late"] = pd.to_numeric(data.late, errors="raise")
    known = data.late.notna()
    if not data.late.dropna().isin([0, 1]).all() or not known.any():
        raise ValueError("At least one binary outcome is required")
    available = data.label_available_at
    if (known & (available.isna() | (available < approved) | (available >= cutoff))).any():
        raise ValueError("Known labels must be available after approval and before cutoff")
    if (~known & available.notna()).any():
        raise ValueError("Unknown labels must have no label availability timestamp")
    for col in SNAPSHOT_NUMERIC:
        data[col] = pd.to_numeric(data[col], errors="raise")
    return data.loc[:, list(RAW_COLUMNS)], data[["order_id", "order_approved_at", "late"]]


def evaluate(inputs, metadata, geo_model, time_model, prior):
    """Score fixed models without fitting or selecting on the evaluation data."""
    if not 0 <= prior <= 1:
        raise ValueError("Invalid training prior")
    time_columns = ["order_approved_at", "order_purchase_timestamp",
                    "order_estimated_delivery_date"]
    scores = {
        "time_geography": geo_model.predict_proba(inputs)[:, 1],
        "time_only_v1": time_model.predict_proba(inputs[time_columns])[:, 1],
        "training_prior": np.full(len(inputs), prior),
    }
    return {name: evaluate_full_queue(metadata, score) for name, score in scores.items()}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True, help="New CSV or parquet dataset")
    parser.add_argument("--provenance", type=Path, required=True, help="Provenance JSON")
    parser.add_argument("--output", type=Path, required=True, help="New aggregate JSON report")
    parser.add_argument("--seen-orders", type=Path, default=ROOT / "data/raw/olist_orders_dataset.csv")
    args = parser.parse_args(argv)
    if args.output.exists():
        raise SystemExit("Output already exists; choose a new report path.")
    provenance = json.loads(args.provenance.read_text(encoding="utf-8"))
    if args.input.suffix.lower() == ".parquet":
        frame = pd.read_parquet(args.input)
    elif args.input.suffix.lower() == ".csv":
        frame = pd.read_csv(args.input, dtype={"order_id": "string"})
    else:
        raise SystemExit("Input must be CSV or parquet.")
    seen = pd.read_csv(args.seen_orders, usecols=["order_id"], dtype="string").order_id
    inputs, metadata = validate_dataset(frame, seen.dropna(), provenance)
    manifest = json.loads((GEO_DIR / "preview_manifest.json").read_text(encoding="utf-8"))
    prepared_path = ROOT / "artifacts/prepared/logistics_v3/manifest.json"
    prepared = json.loads(prepared_path.read_text(encoding="utf-8"))
    if (sha256(prepared_path) != manifest["prepared_manifest_sha256"]
            or prepared.get("pipeline_source_sha256") != pipeline_source_hashes()):
        raise ValueError("Prepared manifest or feature source differs from the preview")
    geo_path = GEO_DIR / "time_geo_preview.joblib"
    if sha256(geo_path) != manifest["model_sha256"]:
        raise ValueError("Geography model hash mismatch")
    geo_model = joblib.load(geo_path)
    time_model = load_frozen_model(V1_DIR)[0]
    benchmark = json.loads((ROOT / "artifacts/experiments/logistics_das041/metrics.json")
                           .read_text(encoding="utf-8"))
    if benchmark["prepared_manifest_sha256"] != manifest["prepared_manifest_sha256"]:
        raise ValueError("Baseline training manifest differs from the preview")
    results = evaluate(inputs, metadata, geo_model, time_model, benchmark["training_prior"])
    report = {
        "dataset_id": provenance["dataset_id"],
        "input_sha256": sha256(args.input),
        "provenance_sha256": sha256(args.provenance),
        "geography_model_sha256": manifest["model_sha256"],
        "observation_cutoff": provenance["observation_cutoff"],
        "independence": "Declared by data provider; requires external verification",
        "metrics": results,
    }
    with args.output.open("x", encoding="utf-8") as f:
        json.dump(report, f, indent=2, allow_nan=False)
    print(f"Aggregate report written to {args.output}")


if __name__ == "__main__":
    main()
