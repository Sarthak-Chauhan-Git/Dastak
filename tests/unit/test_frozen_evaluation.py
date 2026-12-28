import json

import pandas as pd
import pytest

from src.dastak import evaluate_holdout
from src.dastak.models.frozen import INPUT_COLUMNS, load_frozen_model, save_frozen_model


def training_orders():
    return pd.DataFrame({
        "order_id": ["a", "b", "c", "d"],
        "order_approved_at": ["2018-02-01", "2018-02-02", "2018-03-01", "2018-03-02"],
        "order_purchase_timestamp": ["2018-02-01", "2018-02-01", "2018-02-28", "2018-03-01"],
        "order_estimated_delivery_date": ["2018-02-10", "2018-02-12", "2018-03-10", "2018-03-20"],
        "late": [0, 1, 0, 1],
    })


def test_freeze_roundtrip_and_integrity(tmp_path):
    directory = tmp_path / "model"
    manifest = save_frozen_model(training_orders(), directory)
    model, loaded = load_frozen_model(directory)
    assert loaded == manifest
    assert model.predict_proba(training_orders().drop(columns=["late"])).shape == (4, 2)
    with pytest.raises(ValueError):
        save_frozen_model(training_orders(), directory)
    (directory / "pipeline.joblib").write_bytes(b"invalid")
    with pytest.raises(ValueError, match="hash"):
        load_frozen_model(directory)


def test_freeze_rejects_future_training_and_policy_changes(tmp_path):
    data = training_orders()
    data.loc[0, "order_approved_at"] = "2018-04-01"
    with pytest.raises(ValueError):
        save_frozen_model(data, tmp_path / "bad")
    directory = tmp_path / "model"
    save_frozen_model(training_orders(), directory)
    path = directory / "manifest.json"
    manifest = json.loads(path.read_text(encoding="utf-8"))
    manifest["policy"]["daily_capacity"] = 5
    path.write_text(json.dumps(manifest), encoding="utf-8")
    with pytest.raises(ValueError, match="policy"):
        load_frozen_model(directory)


def test_holdout_evaluation_keeps_unknown_and_rejects_development(tmp_path):
    directory = tmp_path / "model"
    save_frozen_model(training_orders(), directory)
    model, manifest = load_frozen_model(directory)
    orders = training_orders().iloc[:3].copy()
    orders["order_approved_at"] = "2018-06-01"
    orders["order_estimated_delivery_date"] = "2018-06-15"
    orders["late"] = [0, 1, None]
    results, _, _ = evaluate_holdout.evaluate_frozen(model, manifest, orders)
    assert (results.orders == 3).all()
    assert (results.known_outcomes == 2).all()
    orders.loc[0, "order_approved_at"] = "2018-05-31"
    with pytest.raises(ValueError, match="boundaries"):
        evaluate_holdout.evaluate_frozen(model, manifest, orders)


def test_invalid_artifact_does_not_open_holdout(tmp_path, monkeypatch):
    def forbidden_query():
        pytest.fail("Holdout queried before artifact verification")

    monkeypatch.setattr(evaluate_holdout, "fetch_final_holdout", forbidden_query)
    assert evaluate_holdout.main(["--model-dir", str(tmp_path / "missing"),
                                  "--output-dir", str(tmp_path / "report")]) == 1
    assert not (tmp_path / "report").exists()


def test_frozen_single_approval_ranking_score(tmp_path):
    directory = tmp_path / "synthetic_model"
    save_frozen_model(training_orders(), directory)
    model, _ = load_frozen_model(directory)
    approval = pd.DataFrame([{
        "order_approved_at": "2018-06-01 10:00:00",
        "order_purchase_timestamp": "2018-06-01 09:30:00",
        "order_estimated_delivery_date": "2018-06-15",
    }], columns=INPUT_COLUMNS)
    assert list(model.classes_) == [0, 1]
    scores = model.predict_proba(approval)
    assert scores.shape == (1, 2)
    assert 0 <= scores[0, 1] <= 1


def test_frozen_rejects_environment_changes(tmp_path):
    directory = tmp_path / "synthetic_model"
    save_frozen_model(training_orders(), directory)
    manifest_path = directory / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["versions"]["python"] = "mismatched"
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
    with pytest.raises(ValueError, match="environment versions"):
        load_frozen_model(directory)
