"""Build a local, ignored asset bundle for the self-contained Render build."""

import csv
import shutil
import tempfile
from pathlib import Path

from dashboard.logistics_preview import read_zip_coordinates
from dashboard.unified_models import MODEL_SPECS, load_local_model, model_metrics

ROOT = Path(__file__).resolve().parents[1]
ARTIFACTS = {
    "prepared/logistics_das061": ("manifest.json",),
    "models/dastak_logistic_v1": ("manifest.json", "pipeline.joblib"),
    "experiments/logistics_das041": (
        "metrics.json", "logistic.joblib", "random_forest.joblib",
        "hist_gradient_boosting.joblib", "mlp.joblib",
    ),
    "experiments/logistics_das061": ("metrics.json", "logistic.joblib"),
    "experiments/logistics_das061_diagnostics": (
        "preview_manifest.json", "time_geo_preview.joblib", "diagnostics.json",
    ),
}


def main():
    for name in MODEL_SPECS:
        load_local_model(name)
        model_metrics(name)
    coordinates = read_zip_coordinates(ROOT / "data/raw/olist_geolocation_dataset.csv")
    bundle = Path(tempfile.mkdtemp(prefix="render-", dir=ROOT / "artifacts"))
    for folder, names in ARTIFACTS.items():
        target = bundle / "artifacts" / folder
        target.mkdir(parents=True)
        for name in names:
            shutil.copyfile(ROOT / "artifacts" / folder / name, target / name)
    lookup = bundle / "zip_medians.csv"
    with lookup.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["geolocation_zip_code_prefix", "geolocation_lat", "geolocation_lng"])
        writer.writerows((prefix, *coordinates[prefix]) for prefix in sorted(coordinates))
    if read_zip_coordinates(lookup) != coordinates:
        raise ValueError("ZIP lookup changed during serialization")
    print(bundle)


if __name__ == "__main__":
    main()
