import json

import numpy as np
import pandas as pd

from src.dastak import evaluate_holdout
from src.dastak.models.frozen import POLICY


class FixedScores:
    def predict_proba(self, features):
        scores = np.linspace(0.1, 0.3, len(features))
        return np.column_stack([1 - scores, scores])


def test_aggregate_report_and_existing_output_guard(tmp_path):
    orders = pd.DataFrame({
        "order_id": ["a", "b", "c"], "order_approved_at": ["2018-06-01"] * 3,
        "order_purchase_timestamp": ["2018-06-01"] * 3,
        "order_estimated_delivery_date": ["2018-06-10"] * 3, "late": [0, 1, None],
    })
    manifest = {"training_late_rate": 0.1, "policy": POLICY,
                "model_sha256": "test", "versions": {}}
    results, bins, slices = evaluate_holdout.evaluate_frozen(FixedScores(), manifest, orders)
    output = tmp_path / "report"
    output.mkdir()
    evaluate_holdout.write_report(output, results, bins, slices, manifest)
    report = json.loads((output / "evaluation.json").read_text(encoding="utf-8"))
    assert len(report["results"]) == 2
    assert all(row["orders"] == 3 for row in report["results"])
    assert (output / "index.html").exists()
    assert evaluate_holdout.main(["--output-dir", str(output)]) == 1
