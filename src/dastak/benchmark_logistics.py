"""Train fixed logistic, forest, boosting and MLP candidates on DAS-040 inputs."""

import argparse
import hashlib
import json
import platform
import time
import warnings
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score
from sklearn.neural_network import MLPClassifier
from threadpoolctl import threadpool_limits

from .data.load_logistics import ROOT
from .data.prepare_training_pipeline import pipeline_source_hashes
from .evaluation.full_queue import evaluate_full_queue
from .features.training_pipeline import RAW_COLUMNS, make_training_pipeline
from .models.frozen import INPUT_COLUMNS, load_frozen_model

SEED = 42


def candidates():
    """Fixed configurations chosen before looking at this validation run."""
    return {
        "logistic": ("scaled", LogisticRegression(max_iter=1000, random_state=SEED)),
        "random_forest": ("tree", RandomForestClassifier(
            n_estimators=160, max_depth=14, min_samples_leaf=20,
            max_features="sqrt", n_jobs=4, random_state=SEED,
        )),
        "hist_gradient_boosting": ("tree", HistGradientBoostingClassifier(
            max_iter=150, max_leaf_nodes=15, min_samples_leaf=30,
            learning_rate=0.08, l2_regularization=1.0,
            early_stopping=False, random_state=SEED,
        )),
        "mlp": ("scaled", MLPClassifier(
            hidden_layer_sizes=(64, 32), activation="relu", solver="adam",
            alpha=0.01, batch_size=256, learning_rate_init=0.001,
            max_iter=40, early_stopping=False, random_state=SEED,
        )),
    }


def validate_inputs(raw, metadata, *, training):
    """Check alignment and cutoff metadata before any estimator sees the data."""
    if tuple(raw.columns) != RAW_COLUMNS or len(raw) != len(metadata) or not len(raw):
        raise ValueError("Unexpected raw input schema or row count")
    if raw.order_id.isna().any() or raw.order_id.duplicated().any():
        raise ValueError("Expected unique order IDs")
    if not raw.order_id.reset_index(drop=True).equals(metadata.order_id.reset_index(drop=True)):
        raise ValueError("Input and metadata IDs do not align")
    approved = pd.to_datetime(metadata.order_approved_at)
    available = pd.to_datetime(metadata.label_available_at)
    known = metadata.late.notna()
    if not metadata.late.dropna().isin([0, 1]).all():
        raise ValueError("Invalid labels")
    cutoff = pd.Timestamp("2018-04-01" if training else "2018-06-01")
    if approved.isna().any() or (approved >= cutoff).any():
        raise ValueError("Approval outside cohort")
    if not training and (approved < pd.Timestamp("2018-04-01")).any():
        raise ValueError("Validation overlaps training period")
    if (known & (available.isna() | (available < approved) | (available >= cutoff))).any():
        raise ValueError("Label not mature at cohort cutoff")
    if training and (not known.all() or metadata.late.nunique() != 2):
        raise ValueError("Training requires mature labels of both classes")


def load_inputs(directory):
    manifest_bytes = (directory / "manifest.json").read_bytes()
    manifest = json.loads(manifest_bytes)
    if manifest.get("pipeline_source_sha256") != pipeline_source_hashes():
        raise ValueError("Prepared feature code differs from the current pipeline")
    x_train = pd.read_parquet(directory / "raw_train.parquet")
    x_val = pd.read_parquet(directory / "raw_validation.parquet")
    train = pd.read_parquet(directory / "train_metadata.parquet")
    val = pd.read_parquet(directory / "validation_metadata.parquet")
    validate_inputs(x_train, train, training=True)
    validate_inputs(x_val, val, training=False)
    if set(train.order_id) & set(val.order_id):
        raise ValueError("Training and validation IDs overlap")
    return x_train, train, x_val, val, hashlib.sha256(manifest_bytes).hexdigest()


def score_candidate(pipeline, x_train, train, x_val, val):
    """Fit the entire pipeline and score the full validation queue."""
    with warnings.catch_warnings(record=True) as caught, threadpool_limits(limits=2):
        warnings.simplefilter("always")
        start = time.perf_counter()
        pipeline.fit(x_train, train.late.astype(int))
        fit_seconds = time.perf_counter() - start
        start = time.perf_counter()
        scores = pipeline.predict_proba(x_val)[:, 1]
        predict_seconds = time.perf_counter() - start
        train_scores = pipeline.predict_proba(x_train)[:, 1]
    metrics = evaluate_full_queue(val, scores)
    known = val.late.notna()
    metrics.update({
        "train_average_precision": float(average_precision_score(train.late, train_scores)),
        "mean_score_known": float(np.mean(scores[known])),
        "observed_late_rate_known": float(val.loc[known, "late"].mean()),
        "fit_seconds": fit_seconds, "validation_predict_seconds": predict_seconds,
        "warnings": sorted({str(w.message) for w in caught}),
    })
    model = pipeline.named_steps["model"]
    if hasattr(model, "n_iter_"):
        metrics["iterations"] = np.asarray(model.n_iter_).tolist()
    return metrics, scores


def compare_frozen_baseline(output, x_val, val, manifest_hash, model_dir):
    """Add a separately frozen time-only comparator to an existing run."""
    path = output / "metrics.json"
    results = json.loads(path.read_text(encoding="utf-8"))
    if results["prepared_manifest_sha256"] != manifest_hash or "time_only_v1" in results:
        raise ValueError("Run differs from prepared data or baseline already exists")
    model, manifest = load_frozen_model(model_dir)
    with threadpool_limits(limits=2):
        start = time.perf_counter()
        scores = model.predict_proba(x_val[list(INPUT_COLUMNS)])[:, 1]
        elapsed = time.perf_counter() - start
    metrics = evaluate_full_queue(val, scores)
    metrics.update({"validation_predict_seconds": elapsed, "model_sha256": manifest["model_sha256"],
                    "model_version": manifest["policy"]["model_version"]})
    pd.DataFrame({"order_id": val.order_id, "risk_score": scores}).to_parquet(
        output / "time_only_v1_validation_scores.parquet", index=False,
    )
    results["time_only_v1"] = metrics
    path.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"Time-only v1: yield={metrics['observed_yield']:.4f}, "
          f"recall={metrics['conditional_recall']:.4f}", flush=True)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=ROOT / "artifacts/prepared/logistics_v3")
    parser.add_argument("--output", type=Path, default=ROOT / "artifacts/experiments/logistics_das041")
    parser.add_argument("--compare-v1-only", action="store_true",
                        help="Add the trusted frozen time-only baseline to an existing run")
    parser.add_argument("--v1-model-dir", type=Path,
                        default=ROOT / "artifacts/models/dastak_logistic_v1")
    args = parser.parse_args(argv)
    if args.compare_v1_only:
        _, _, x_val, val, manifest_hash = load_inputs(args.data)
        compare_frozen_baseline(args.output, x_val, val, manifest_hash, args.v1_model_dir)
        return 0
    if args.output.exists():
        raise SystemExit("Output exists. Choose a new directory to preserve previous runs.")
    x_train, train, x_val, val, manifest_hash = load_inputs(args.data)
    args.output.mkdir(parents=True, exist_ok=False)
    prior = float(train.late.mean())
    results = {
        "seed": SEED, "prepared_manifest_sha256": manifest_hash,
        "versions": {"python": platform.python_version(), "scikit-learn": sklearn.__version__,
                     "numpy": np.__version__, "pandas": pd.__version__},
        "training_prior": prior,
        "constant_baseline": evaluate_full_queue(val, np.full(len(val), prior)),
        "models": {},
    }
    for name, (profile, estimator) in candidates().items():
        print(f"Training {name}...", flush=True)
        pipeline = make_training_pipeline(estimator, profile=profile)
        metrics, scores = score_candidate(pipeline, x_train, train, x_val, val)
        metrics["profile"] = profile
        metrics["parameters"] = estimator.get_params(deep=False)
        joblib.dump(pipeline, args.output / f"{name}.joblib")
        pd.DataFrame({"order_id": val.order_id, "risk_score": scores}).to_parquet(
            args.output / f"{name}_validation_scores.parquet", index=False,
        )
        results["models"][name] = metrics
        (args.output / "metrics.json").write_text(
            json.dumps(results, indent=2), encoding="utf-8",
        )
        print(f"{name}: yield={metrics['observed_yield']:.4f}, "
              f"recall={metrics['conditional_recall']:.4f}, "
              f"AP={metrics['known_average_precision']:.4f}, "
              f"fit={metrics['fit_seconds']:.1f}s", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
