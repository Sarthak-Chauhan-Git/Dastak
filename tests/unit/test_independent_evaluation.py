import numpy as np
import pandas as pd
import pytest

from dastak.evaluate_independent import EVIDENCE_FIELDS, evaluate, validate_dataset
from dastak.features.training_pipeline import RAW_COLUMNS


def provenance():
    return {
        "dataset_id": "synthetic-test",
        "source_description": "Synthetic fixture only",
        "independent_of_development": True,
        "observation_cutoff": "2021-01-01",
        "feature_evidence": {name: "Synthetic fixture" for name in EVIDENCE_FIELDS},
    }


def fixture():
    rows = []
    for index in range(3):
        row = dict.fromkeys(RAW_COLUMNS, np.nan)
        row.update(order_id=f"new-{index}", order_purchase_timestamp="2020-01-01 09:00",
                   order_approved_at="2020-01-01 10:00",
                   order_estimated_delivery_date="2020-01-07",
                   customer_state="SP", late=[0, 1, np.nan][index],
                   label_available_at=["2020-01-05", "2020-01-09", None][index])
        rows.append(row)
    return pd.DataFrame(rows)


def test_validation_separates_labels_and_rejects_overlap():
    inputs, metadata = validate_dataset(fixture(), {"old"}, provenance())
    assert "late" not in inputs and "label_available_at" not in inputs
    assert len(metadata) == 3 and metadata.late.isna().sum() == 1
    with pytest.raises(ValueError, match="overlaps"):
        validate_dataset(fixture(), {"new-0"}, provenance())


def test_validation_rejects_unverified_or_future_labels():
    p = provenance()
    p["independent_of_development"] = False
    with pytest.raises(ValueError, match="attestation"):
        validate_dataset(fixture(), set(), p)
    frame = fixture()
    frame.loc[1, "label_available_at"] = "2021-01-02"
    with pytest.raises(ValueError, match="before cutoff"):
        validate_dataset(frame, set(), provenance())
    frame = fixture()
    frame.loc[0, "order_approved_at"] = "2018-05-01"
    with pytest.raises(ValueError, match="Approvals"):
        validate_dataset(frame, set(), provenance())
    with pytest.raises(ValueError, match="exactly"):
        validate_dataset(fixture().assign(actual_delivery="2020-01-05"), set(), provenance())


def test_fixed_evaluation_preserves_unknowns():
    class Model:
        def predict_proba(self, inputs):
            assert "late" not in inputs
            return np.tile([0.7, 0.3], (len(inputs), 1))

    inputs, metadata = validate_dataset(fixture(), set(), provenance())
    metrics = evaluate(inputs, metadata, Model(), Model(), 0.1)
    assert metrics["time_geography"]["unknown_outcomes"] == 1
    assert metrics["training_prior"]["known_late"] == 1
