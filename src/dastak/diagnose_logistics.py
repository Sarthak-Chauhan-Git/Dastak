"""Run controlled feature ablations and temporal calibration diagnostics."""

import argparse
import hashlib
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression

from .benchmark_logistics import SEED, load_inputs, score_candidate
from .data.load_logistics import ROOT
from .evaluation.full_queue import evaluate_full_queue
from .evaluation.queue import select_daily_reviews
from .features.engineering import APPROVAL_FEATURES, PROMISED_FEATURES
from .features.training_pipeline import make_training_pipeline

TIME = {*APPROVAL_FEATURES, *PROMISED_FEATURES, "approval_lag_invalid"}
GEO = {"customer_state", "mean_item_distance_km", "max_distance_km",
       "distance_coverage", "cross_state_fraction"}
ORDER = {"item_count", "seller_count", "total_price", "total_freight"}
PRODUCT = {"total_weight_g", "total_volume_cm3", "category_count", "primary_category"}
GROUPS = {
    "time": TIME,
    "time_customer": TIME | {"customer_state"},
    "time_geo": TIME | GEO,
    "no_geo": TIME | ORDER | PRODUCT,
    "no_product": TIME | GEO | ORDER,
}


def ablation_pipeline(columns):
    pipeline = make_training_pipeline(LogisticRegression(max_iter=1000, random_state=SEED))
    original = pipeline.named_steps["preprocess"]
    blocks = []
    for name, transformer, selected in original.transformers:
        subset = [c for c in selected if c in columns]
        if subset:
            transformer = clone(transformer)
            if "scale" in transformer.named_steps:
                transformer.set_params(scale__n_continuous=len(subset))
            blocks.append((name, transformer, subset))
    pipeline.set_params(preprocess=ColumnTransformer(blocks, remainder="drop"))
    return pipeline


def daily_yield_difference(meta, left, right, *, repeats=2000):
    """Paired day-block bootstrap of observed yield differences."""
    def daily(scores):
        frame = meta.copy()
        frame["risk_score"] = scores
        selected = select_daily_reviews(frame)
        return selected.groupby("approval_day").agg(
            found=("late", lambda s: int((s == 1).sum())), slots=("order_id", "size"),
        )

    a, b = daily(left).align(daily(right), join="inner", axis=0)
    if a.empty or not a.slots.equals(b.slots):
        raise ValueError("Daily review capacities must align")
    difference = (a.found - b.found).to_numpy()
    slots = a.slots.to_numpy()
    rng = np.random.default_rng(SEED)
    samples = rng.integers(0, len(a), size=(repeats, len(a)))
    delta = difference[samples].sum(axis=1) / slots[samples].sum(axis=1)
    return {"days": len(a), "yield_difference": float(difference.sum() / slots.sum()),
            "bootstrap_95_interval": np.quantile(delta, [0.025, 0.975]).tolist()}


def calibration_experiment(meta, scores):
    """Fit sigmoid calibration on mature April labels and evaluate on May."""
    approved = pd.to_datetime(meta.order_approved_at)
    available = pd.to_datetime(meta.label_available_at)
    known = meta.late.notna()
    april = ((approved >= "2018-04-01") & (approved < "2018-05-01") & known
             & (available < "2018-05-01"))
    may = (approved >= "2018-05-01") & (approved < "2018-06-01")
    if meta.loc[april, "late"].nunique() != 2 or not may.any():
        raise ValueError("Insufficient mature calibration or evaluation data")
    clipped = np.clip(np.asarray(scores), 1e-6, 1 - 1e-6)
    logits = np.log(clipped / (1 - clipped)).reshape(-1, 1)
    calibrator = LogisticRegression(random_state=SEED)
    calibrator.fit(logits[april], meta.loc[april, "late"].astype(int))
    calibrated = calibrator.predict_proba(logits[may])[:, 1]
    may_meta = meta.loc[may].reset_index(drop=True)
    known_may = may_meta.late.notna()
    return {
        "april_mature_rows": int(april.sum()), "may_rows": int(may.sum()),
        "may_known": int(known_may.sum()),
        "sigmoid_slope": float(calibrator.coef_[0, 0]),
        "sigmoid_intercept": float(calibrator.intercept_[0]),
        "may_raw": evaluate_full_queue(may_meta, np.asarray(scores)[may]),
        "may_calibrated": evaluate_full_queue(may_meta, calibrated),
        "may_mean_raw_known": float(np.asarray(scores)[may][known_may].mean()),
        "may_mean_calibrated_known": float(calibrated[known_may].mean()),
        "may_observed_rate_known": float(may_meta.loc[known_may, "late"].mean()),
    }


def coverage_slices(raw, meta, scores):
    """Describe missing outcomes without assigning them a class."""
    frame = meta.copy().reset_index(drop=True)
    frame["risk_score"] = scores
    selected = select_daily_reviews(frame)
    frame["reviewed"] = frame.index.isin(selected.index)
    approved = pd.to_datetime(frame.order_approved_at)
    promised = pd.to_datetime(raw.order_estimated_delivery_date).reset_index(drop=True)
    frame["month"] = approved.dt.strftime("%Y-%m")
    frame["distance_band"] = pd.cut(
        raw.mean_item_distance_km.reset_index(drop=True).astype(float),
        [-np.inf, 100, 500, 1000, 2000, np.inf],
    ).astype("string").fillna("missing")
    frame["promise_band"] = pd.cut(
        (promised.dt.normalize() - approved.dt.normalize()).dt.days,
        [-np.inf, 2, 7, 14, 28, np.inf],
    ).astype("string").fillna("missing")
    rows = []
    for dimension in ("month", "distance_band", "promise_band"):
        for label, group in frame.groupby(dimension, observed=True):
            reviewed = group.loc[group.reviewed]
            rows.append({"dimension": dimension, "slice": str(label), "orders": len(group),
                         "unknown": int(group.late.isna().sum()),
                         "reviewed": len(reviewed),
                         "reviewed_unknown": int(reviewed.late.isna().sum()),
                         "known_late": int((group.late == 1).sum())})
    return rows


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=ROOT / "artifacts/prepared/logistics_v3")
    parser.add_argument("--benchmark", type=Path,
                        default=ROOT / "artifacts/experiments/logistics_das041")
    parser.add_argument("--output", type=Path,
                        default=ROOT / "artifacts/experiments/logistics_das042_final")
    args = parser.parse_args(argv)
    if args.output.exists():
        raise SystemExit("Output exists; choose a new directory.")
    x_train, train, x_val, val, manifest_hash = load_inputs(args.data)
    benchmark = json.loads((args.benchmark / "metrics.json").read_text(encoding="utf-8"))
    if benchmark["prepared_manifest_sha256"] != manifest_hash:
        raise ValueError("Benchmark and preparation manifests differ")
    full = pd.read_parquet(args.benchmark / "logistic_validation_scores.parquet")
    if not full.order_id.equals(val.order_id):
        raise ValueError("Validation scores do not align")
    args.output.mkdir(parents=True, exist_ok=False)
    scores = {"full": full.risk_score.to_numpy()}
    results = {"prepared_manifest_sha256": manifest_hash, "ablations": {
        "full": benchmark["models"]["logistic"],
    }}
    for name, columns in GROUPS.items():
        print(f"Fitting {name}...", flush=True)
        pipeline = ablation_pipeline(columns)
        metrics, scores[name] = score_candidate(pipeline, x_train, train, x_val, val)
        results["ablations"][name] = metrics
        if name == "time_geo":
            model_path = args.output / "time_geo_preview.joblib"
            joblib.dump(pipeline, model_path)
            preview_manifest = {
                "status": "experimental_preview",
                "model_sha256": hashlib.sha256(model_path.read_bytes()).hexdigest(),
                "prepared_manifest_sha256": manifest_hash,
                "features": sorted(columns),
                "limitations": "Seller assignment and location timing are unverified",
            }
            (args.output / "preview_manifest.json").write_text(
                json.dumps(preview_manifest, indent=2), encoding="utf-8",
            )
    results["paired_bootstrap"] = {
        "full_minus_no_geo": daily_yield_difference(val, scores["full"], scores["no_geo"]),
        "full_minus_no_product": daily_yield_difference(val, scores["full"], scores["no_product"]),
        "time_geo_minus_time": daily_yield_difference(val, scores["time_geo"], scores["time"]),
        "time_geo_minus_customer": daily_yield_difference(
            val, scores["time_geo"], scores["time_customer"],
        ),
    }
    results["calibration"] = calibration_experiment(val, scores["full"])
    results["coverage_slices"] = coverage_slices(x_val, val, scores["full"])
    pd.DataFrame({"order_id": val.order_id, **scores}).to_parquet(
        args.output / "validation_scores.parquet", index=False,
    )
    (args.output / "diagnostics.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    print("Diagnostics saved to", args.output, flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
