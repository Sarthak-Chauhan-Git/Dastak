import pandas as pd
import pytest

from src.dastak.benchmark_logistics import candidates, validate_inputs
from src.dastak.features.training_pipeline import RAW_COLUMNS


def inputs():
    raw = pd.DataFrame({c: [None, None] for c in RAW_COLUMNS})
    raw["order_id"] = ["a", "b"]
    metadata = pd.DataFrame({
        "order_id": ["a", "b"],
        "order_approved_at": ["2018-01-01", "2018-02-01"],
        "label_available_at": ["2018-01-03", "2018-02-03"],
        "late": [0, 1],
    })
    return raw, metadata


def test_candidates_have_fixed_profiles():
    models = candidates()
    assert set(models) == {"logistic", "random_forest", "hist_gradient_boosting", "mlp"}
    assert models["mlp"][0] == "scaled"
    assert not models["mlp"][1].early_stopping
    assert models["random_forest"][0] == "tree"


def test_input_alignment_and_label_maturity():
    raw, meta = inputs()
    validate_inputs(raw, meta, training=True)
    with pytest.raises(ValueError, match="do not align"):
        validate_inputs(raw, meta.iloc[::-1], training=True)
    meta.loc[0, "label_available_at"] = "2018-04-01"
    with pytest.raises(ValueError, match="not mature"):
        validate_inputs(raw, meta, training=True)
