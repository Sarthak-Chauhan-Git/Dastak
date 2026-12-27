"""Versioned model policy and trusted local artifact checks."""

import hashlib
import json
import sys
from pathlib import Path

import joblib
import pandas as pd
import sklearn
from sklearn.linear_model import LogisticRegression

from .baseline import build_classifier_pipeline

MODEL_VERSION = "dastak-logistic-v1"
INPUT_COLUMNS = ["order_approved_at", "order_purchase_timestamp", "order_estimated_delivery_date"]
POLICY = {
    "model_version": MODEL_VERSION,
    "train_cutoff_exclusive": "2018-04-01",
    "validation_cutoff_exclusive": "2018-06-01",
    "holdout_start_inclusive": "2018-06-01",
    "observation_cutoff_exclusive": "2018-10-01",
    "input_columns": INPUT_COLUMNS,
    "daily_capacity": 20,
    "queue": "end-of-day descending score, ascending order ID for ties",
    "label": "valid delivery date after promised date; delivery before cutoff",
    "unknown": "retain in queue; exclude from binary outcome metrics",
    "selection_metric": "known late selected per review slot",
    "threshold_diagnostic": 0.5,
    "calibration": "none; scores are provisional ranking scores",
    "baseline": "training prior with deterministic order ID tie breaks",
}
SOURCE_FILES = (
    "models/frozen.py", "models/baseline.py", "features/engineering.py",
    "features/preprocessing.py", "data/cohorts.py", "evaluation/queue.py",
    "evaluation/full_queue.py", "evaluation/calibration.py", "evaluate_holdout.py",
)


def sha256_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def source_hashes():
    root = Path(__file__).resolve().parents[1]
    return {name: sha256_file(root / name) for name in SOURCE_FILES}


def versions():
    return {"python": sys.version.split()[0], "pandas": pd.__version__,
            "scikit_learn": sklearn.__version__, "joblib": joblib.__version__}


def fit_frozen_pipeline(training):
    """Fit exclusively on valid, pre-cutoff training rows."""
    if training.empty or training.order_id.isna().any() or training.order_id.duplicated().any():
        raise ValueError("Unique nonempty training IDs are required")
    approved = pd.to_datetime(training.order_approved_at, format="mixed")
    if approved.isna().any() or (approved >= pd.Timestamp(POLICY["train_cutoff_exclusive"])).any():
        raise ValueError("Training approvals must precede the training cutoff")
    if set(training.late.dropna().unique()) != {0, 1} or training.late.isna().any():
        raise ValueError("Training requires both binary classes")
    model = build_classifier_pipeline(
        LogisticRegression(max_iter=1000, random_state=42), include_promised_lead=True
    )
    model.fit(training[INPUT_COLUMNS], training.late)
    return model


def save_frozen_model(training, output):
    """Create a new local artifact directory and record its integrity metadata."""
    output = Path(output)
    if output.exists():
        raise ValueError("Artifact directory already exists")
    model = fit_frozen_pipeline(training)
    hashes = source_hashes()
    fingerprint = pd.util.hash_pandas_object(
        training[["order_id", *INPUT_COLUMNS, "late"]], index=False
    ).values.tobytes()
    output.mkdir(parents=True, exist_ok=False)
    model_path = output / "pipeline.joblib"
    joblib.dump(model, model_path)
    manifest = {
        "policy": POLICY, "versions": versions(), "source_sha256": hashes,
        "model_sha256": sha256_file(model_path), "training_orders": len(training),
        "training_late_rate": float(training.late.mean()),
        "training_fingerprint_sha256": hashlib.sha256(fingerprint).hexdigest(),
        "estimator": "LogisticRegression(max_iter=1000, random_state=42)",
    }
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest


def load_frozen_model(directory):
    """Verify a trusted local artifact before deserializing it."""
    directory = Path(directory)
    manifest = json.loads((directory / "manifest.json").read_text(encoding="utf-8"))
    if manifest["policy"] != POLICY or manifest["source_sha256"] != source_hashes():
        raise ValueError("Frozen policy or source code has changed")
    if manifest["versions"] != versions():
        raise ValueError("Frozen environment versions have changed")
    model_path = directory / "pipeline.joblib"
    if manifest["model_sha256"] != sha256_file(model_path):
        raise ValueError("Frozen model hash mismatch")
    return joblib.load(model_path), manifest
