"""Exercise workspace navigation and session controls without model artifacts."""

from pathlib import Path

from streamlit.testing.v1 import AppTest

from dashboard.unified_models import MODEL_SPECS

APP = Path(__file__).resolve().parents[2] / "dashboard/app.py"


def click(app, label):
    next(button for button in app.button if button.label == label).click().run()
    assert not app.exception


def test_navigation_queue_pagination_and_reset():
    app = AppTest.from_file(str(APP), default_timeout=30).run()
    assert not app.exception
    app.session_state["input_notice"] = {"count": 1, "errors": [("A", "Invalid ZIP")]}
    app.run()
    assert not app.exception
    assert any("Added 1" in toast.value for toast in app.toast)
    assert any("Invalid ZIP" in toast.value for toast in app.toast)
    assert not app.success and not app.warning
    click(app, "Queue")
    assert app.title[0].value == "Review queue"
    click(app, "Assess")
    click(app, "Dark mode")
    assert app.session_state["dark_mode"] is True
    click(app, "Light mode")
    assert app.session_state["dark_mode"] is False
    click(app, "CSV upload")
    assert len(app.file_uploader) == 1
    click(app, "Single order")
    app.text_input(key="item_0_0_0_seller").set_value("Seller A")
    click(app, "Add item")
    assert app.session_state["item_drafts"][0]["seller_reference"] == "Seller A"
    click(app, "Previous")
    assert app.text_input(key="item_0_0_0_seller").value == "Seller A"
    rows = [
        {"Order": f"ORD-{i:02}", "Approved": "2020-01-01", "Customer state": "RJ",
         "Area": "Rio", "Items": 1, "Sellers": 1, "Distance km": 100,
         "Promise days": 7, "Location coverage": "1/1 items mapped",
         "Score": 0.15 - i * 0.005, "Class at 0.5": "On time"}
        for i in range(12)
    ]
    app.session_state["unified_orders"] = [{"display": {"Order": r["Order"]}} for r in rows]
    app.session_state["unified_scores"] = {next(iter(MODEL_SPECS)): rows}
    click(app, "Review queue")
    table = app.get("html")[0].proto.body
    assert table.count("<tr") == 11
    assert "15.0%" in table
    assert "Class at 0.5" in table
    app.toggle[0].set_value(True).run()
    assert app.get("html")[0].proto.body == table
    app.slider[0].set_value(4).run()
    assert app.get("html")[0].proto.body.count("<tr") == 5
    app.toggle[0].set_value(False).run()
    click(app, "Mark reviewed")
    assert "Reviewed" in app.get("html")[0].proto.body
    click(app, "Next")
    assert app.get("html")[0].proto.body.count("<tr") == 3
    click(app, "Reset")
    click(app, "Reset session")
    assert not app.session_state.get("unified_orders", [])
    click(app, "Model insights")
    click(app, "Compare all metrics")
