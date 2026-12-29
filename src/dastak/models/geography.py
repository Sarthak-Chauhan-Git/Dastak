"""Shared artifact checks for the DAS-061 geography preview."""

import json
from pathlib import Path

import joblib

from ..data.prepare_training_pipeline import pipeline_source_hashes
from .frozen import sha256_file

ROOT = Path(__file__).resolve().parents[3]
BENCHMARK = ROOT / "artifacts/experiments/logistics_das061"
DIAGNOSTICS = ROOT / "artifacts/experiments/logistics_das061_diagnostics"
PREPARED = ROOT / "artifacts/prepared/logistics_das061/manifest.json"


def verified_preview():
    manifest = json.loads((DIAGNOSTICS / "preview_manifest.json").read_text(encoding="utf-8"))
    prepared = json.loads(PREPARED.read_text(encoding="utf-8"))
    expected = manifest["prepared_manifest_sha256"]
    if sha256_file(PREPARED) != expected or prepared["pipeline_source_sha256"] != pipeline_source_hashes():
        raise ValueError("Prepared manifest or feature source differs from the preview")
    path = DIAGNOSTICS / "time_geo_preview.joblib"
    if sha256_file(path) != manifest["model_sha256"]:
        raise ValueError("Geography model hash mismatch")
    return path, manifest


def linked_results(path, manifest):
    results = json.loads(path.read_text(encoding="utf-8"))
    if results["prepared_manifest_sha256"] != manifest["prepared_manifest_sha256"]:
        raise ValueError("Experiment results and geography preview use different preparation manifests")
    return results


def load_preview():
    path, manifest = verified_preview()
    return joblib.load(path), manifest
