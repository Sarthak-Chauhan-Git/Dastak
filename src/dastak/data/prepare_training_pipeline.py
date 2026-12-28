"""Prepare reproducible raw inputs and train-fitted preprocessing for DAS-040."""

import argparse
import hashlib
import json
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import psycopg
import sklearn

from ..features.training_pipeline import RAW_COLUMNS, SKEWED, make_training_pipeline
from .load_logistics import ROOT, local_database_url

PIPELINE_QUERY = """
SELECT f.*,
       CASE WHEN f.order_approved_at < timestamp '2018-04-01'
            THEN 'train' ELSE 'validation' END AS cohort,
       CASE WHEN o.order_delivered_customer_date >= f.order_approved_at
                 AND o.order_delivered_customer_date <
                     CASE WHEN f.order_approved_at < timestamp '2018-04-01'
                          THEN timestamp '2018-04-01' ELSE timestamp '2018-06-01' END
            THEN l.late END AS late,
       CASE WHEN l.late IS NOT NULL
                 AND o.order_delivered_customer_date >= f.order_approved_at
                 AND o.order_delivered_customer_date <
                     CASE WHEN f.order_approved_at < timestamp '2018-04-01'
                          THEN timestamp '2018-04-01' ELSE timestamp '2018-06-01' END
            THEN o.order_delivered_customer_date END AS label_available_at
FROM dastak_logistics.order_features f
JOIN dastak.orders o USING (order_id)
JOIN dastak.order_labels l USING (order_id)
WHERE f.order_approved_at < timestamp '2018-06-01'
ORDER BY f.order_approved_at, f.order_id
"""


def fetch_pipeline_development():
    with psycopg.connect(local_database_url(), connect_timeout=5) as conn:
        conn.execute("SET TRANSACTION READ ONLY")
        conn.execute("SET LOCAL statement_timeout = '120s'")
        with conn.cursor() as cur:
            cur.execute(PIPELINE_QUERY)
            frame = pd.DataFrame(cur.fetchall(), columns=[c.name for c in cur.description])
        manifest = dict(conn.execute(
            "SELECT filename, sha256 FROM dastak_logistics.source_manifest ORDER BY filename"
        ).fetchall())
    return frame, manifest


def pipeline_source_hashes():
    paths = (
        "src/dastak/features/engineering.py", "src/dastak/features/logistics.py",
        "src/dastak/features/training_pipeline.py", "sql/08_logistics_features.sql",
    )
    return {path: hashlib.sha256((ROOT / path).read_bytes()).hexdigest() for path in paths}


def split_development(frame):
    """Use only the development query's mature training labels and validation queue."""
    required = {*RAW_COLUMNS, "cohort", "late", "label_available_at"}
    if not required.issubset(frame.columns) or frame.order_id.isna().any():
        raise ValueError("Missing required development data")
    if frame.order_id.duplicated().any():
        raise ValueError("Duplicate order IDs")
    approved = pd.to_datetime(frame.order_approved_at, format="mixed", errors="raise")
    if approved.isna().any() or (approved >= pd.Timestamp("2018-06-01")).any():
        raise ValueError("Unexpected approval outside development period")
    expected = np.where(approved < pd.Timestamp("2018-04-01"), "train", "validation")
    if not np.array_equal(frame.cohort.to_numpy(), expected):
        raise ValueError("Cohort does not match approval date")
    if not frame.late.dropna().isin([0, 1]).all():
        raise ValueError("Labels must be 0, 1, or unknown")
    available = pd.to_datetime(frame.label_available_at, format="mixed", errors="raise")
    cutoff = pd.Series(np.where(expected == "train", np.datetime64("2018-04-01"),
                                np.datetime64("2018-06-01")), index=frame.index)
    known = frame.late.notna()
    if (known & (available.isna() | (available < approved) | (available >= cutoff))).any():
        raise ValueError("Label is not mature at its cohort cutoff")
    train = frame.loc[(expected == "train") & frame.late.notna()]
    validation = frame.loc[expected == "validation"]
    if train.empty or validation.empty:
        raise ValueError("Both development partitions are required")

    def separate(part):
        X = part.loc[:, list(RAW_COLUMNS)].reset_index(drop=True)
        metadata = part[["order_id", "order_approved_at", "late", "label_available_at"]]
        metadata = metadata.reset_index(drop=True)
        return X, metadata

    return *separate(train), *separate(validation)


def walk_forward_folds(metadata, windows):
    """Yield positional training, full validation queue and mature validation indices.

    Each window is a (start, end) pair. Label availability is metadata only.
    """
    approved = pd.to_datetime(metadata.order_approved_at, format="mixed", errors="raise")
    available = pd.to_datetime(metadata.label_available_at, format="mixed", errors="raise")
    known = metadata.late.notna()
    if approved.isna().any() or metadata.order_id.duplicated().any():
        raise ValueError("Expected unique approved orders")
    if (known & (available.isna() | (available < approved))).any():
        raise ValueError("Invalid label availability")
    previous_end = None
    for start, end in windows:
        start, end = pd.Timestamp(start), pd.Timestamp(end)
        if start >= end or (previous_end is not None and start < previous_end):
            raise ValueError("Windows must be ordered and non-overlapping")
        train = (approved < start) & known & available.notna() & (available < start)
        queue = (approved >= start) & (approved < end)
        mature = queue & known & available.notna() & (available < end)
        yield np.flatnonzero(train), np.flatnonzero(queue), np.flatnonzero(mature)
        previous_end = end


def prepare_profiles(frame):
    """Fit preprocessing on training only. No classifier is fitted here."""
    x_train, meta_train, x_val, meta_val = split_development(frame)
    profiles = {}
    for profile in ("scaled", "tree"):
        pipeline = make_training_pipeline(profile=profile)
        train_values = np.asarray(pipeline.fit_transform(x_train), dtype=np.float32)
        val_values = np.asarray(pipeline.transform(x_val), dtype=np.float32)
        if not np.isfinite(train_values).all() or not np.isfinite(val_values).all():
            raise ValueError("Non-finite transformed values")
        names = pipeline.get_feature_names_out()
        profiles[profile] = (
            pipeline,
            pd.DataFrame(train_values, columns=names),
            pd.DataFrame(val_values, columns=names),
        )
    return x_train, meta_train, x_val, meta_val, profiles


def quality_summary(pipeline, X):
    """Describe transformations using the already fitted training limits."""
    features = pipeline.named_steps["features"].transform(X)
    clipper = pipeline.named_steps["preprocess"].named_transformers_["skewed"].named_steps["clip"]
    return {
        "rows": len(features),
        "rows_with_invalid_numeric_values": int(features.invalid_numeric_count.gt(0).sum()),
        "missing_by_feature": {c: int(features[c].isna().sum()) for c in features},
        "upper_limits": {c: float(v) if np.isfinite(v) else None
                         for c, v in zip(SKEWED, clipper.upper_, strict=True)},
        "capped_by_feature": {c: int(features[c].gt(v).sum())
                              for c, v in zip(SKEWED, clipper.upper_, strict=True)},
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepare-snapshot", action="store_true",
                        help="Acknowledge experimental snapshot timing assumptions")
    parser.add_argument("--output", type=Path, default=ROOT / "artifacts/prepared/logistics_v3")
    args = parser.parse_args(argv)
    if not args.prepare_snapshot:
        print("Pass --prepare-snapshot to prepare experimental features.")
        return 0
    if args.output.exists():
        print("Output already exists; choose a new directory.", file=sys.stderr)
        return 1
    try:
        frame, hashes = fetch_pipeline_development()
        x_train, meta_train, x_val, meta_val, profiles = prepare_profiles(frame)
        args.output.mkdir(parents=True, exist_ok=False)
        x_train.to_parquet(args.output / "raw_train.parquet", index=False)
        x_val.to_parquet(args.output / "raw_validation.parquet", index=False)
        meta_train.to_parquet(args.output / "train_metadata.parquet", index=False)
        meta_val.to_parquet(args.output / "validation_metadata.parquet", index=False)
        feature_names = {}
        for name, (pipeline, train_values, val_values) in profiles.items():
            joblib.dump(pipeline, args.output / f"preprocessing_{name}.joblib")
            train_values.to_parquet(args.output / f"X_train_{name}.parquet", index=False)
            val_values.to_parquet(args.output / f"X_validation_{name}.parquet", index=False)
            feature_names[name] = list(train_values.columns)
        scaled_pipeline = profiles["scaled"][0]
        quality = {
            "train": quality_summary(scaled_pipeline, x_train),
            "validation": quality_summary(scaled_pipeline, x_val),
        }
        (args.output / "quality_report.json").write_text(
            json.dumps(quality, indent=2), encoding="utf-8",
        )
        manifest = {
            "feature_set": "logistics_snapshot_v3_experimental",
            "availability": "Seller assignment and product snapshot timing are unverified",
            "train_before": "2018-04-01", "validation_before": "2018-06-01",
            "training_rows": len(x_train), "validation_rows": len(x_val),
            "validation_known_labels": int(meta_val.late.notna().sum()),
            "upper_quantile": 0.995, "feature_names": feature_names,
            "source_sha256": hashes,
            "pipeline_source_sha256": pipeline_source_hashes(),
            "query_sha256": hashlib.sha256(PIPELINE_QUERY.encode()).hexdigest(),
            "versions": {"pandas": pd.__version__, "numpy": np.__version__,
                         "scikit-learn": sklearn.__version__, "joblib": joblib.__version__},
        }
        (args.output / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
        print(f"Prepared {len(x_train)} training and {len(x_val)} validation rows "
              "for scaled and tree profiles.")
        return 0
    except (OSError, ValueError, psycopg.Error, ImportError) as exc:
        print(f"Preparation failed: {type(exc).__name__}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
