"""Unified local Dastak workspace for order scoring and review."""

from datetime import date, datetime, time
from html import escape
from os import environ
from pathlib import Path

import pandas as pd
import streamlit as st

from dashboard.branding import load_brand_images
from dashboard.logistics_preview import STATES, rank_preview, read_zip_coordinates
from dashboard.theme import apply_theme
from dashboard.unified_models import MODEL_SPECS, load_local_model, model_metrics
from dashboard.unified_orders import (
    UNIFIED_COLUMNS,
    group_csv,
    normalize_orders,
    score_orders,
)

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_MODEL = next(iter(MODEL_SPECS))

_, favicon = load_brand_images(ROOT / "logo.png")
st.set_page_config(page_title="Dastak | Order workspace", page_icon=favicon, layout="wide", initial_sidebar_state="auto")


@st.cache_resource
def candidate(name):
    return load_local_model(name)


@st.cache_data(show_spinner="Loading ZIP reference coordinates…")
def coordinates():
    path = environ.get("DASTAK_ZIP_LOOKUP", ROOT / "data/raw/olist_geolocation_dataset.csv")
    return read_zip_coordinates(path)


def set_state(key, value):
    st.session_state[key] = value


def toggle_theme():
    st.session_state["dark_mode"] = not st.session_state.get("dark_mode", False)


def add_orders(orders):
    normalized, errors = normalize_orders(orders, coordinates())
    existing = {o["display"]["Order"]: o for o in st.session_state.get("unified_orders", [])}
    existing.update({o["display"]["Order"]: o for o in normalized})
    st.session_state["unified_orders"] = list(existing.values())
    st.session_state["unified_scores"] = {}
    if normalized:
        st.session_state["latest_ref"] = normalized[-1]["display"]["Order"]
    st.session_state["input_notice"] = {
        "count": len(normalized), "errors": errors,
    }


def scored_orders(name):
    orders = st.session_state.get("unified_orders", [])
    if not orders:
        return []
    cache = st.session_state.setdefault("unified_scores", {})
    if name not in cache:
        key = MODEL_SPECS[name][0]
        cache[name] = score_orders(candidate(name), orders, time_only=key == "v1")
    return cache[name]


def item_fields(generation):
    """Keep one editable item visible and retain the other item drafts."""
    drafts = st.session_state.setdefault("item_drafts", [{}])
    index = st.session_state.get("item_index", 0)
    item = drafts[index]
    revision = st.session_state.get("item_revision", 0)
    prefix = f"item_{generation}_{revision}_{index}_"
    columns = st.columns([1.3, 1.2, 1, .8])
    seller = columns[0].text_input("Seller reference :red[*]", item.get("seller_reference", ""),
                                   placeholder="Seller-1", key=prefix+"seller")
    zip_code = columns[1].text_input("Seller ZIP :red[*]", item.get("seller_zip", ""),
                                     placeholder="01001", key=prefix+"zip")
    state = columns[2].selectbox("Seller state :red[*]", STATES,
                                 index=STATES.index(item.get("seller_state", "SP")), key=prefix+"state")
    qty = columns[3].number_input("Quantity :red[*]", min_value=1, value=item.get("quantity", 1),
                                  step=1, key=prefix+"qty")
    previous, next_item, add, details, remove = st.columns([1.25, 1, 1.25, 1.65, 1.2])
    back = previous.form_submit_button("Previous", disabled=index == 0, width="stretch")
    forward = next_item.form_submit_button("Next", disabled=index == len(drafts)-1, width="stretch")
    append = add.form_submit_button("Add item", width="stretch")
    delete = remove.form_submit_button("Remove", disabled=len(drafts) == 1, width="stretch")
    values = {"seller_reference": seller, "seller_zip": zip_code, "seller_state": state, "quantity": qty}
    with details.popover("Product details", width="stretch"):
        st.caption("Enter values for one unit. Leave unknown values blank.")
        values["category"] = st.text_input("Category", item.get("category", ""),
                                           placeholder="computers", key=prefix+"category")
        for field, label in (("unit_price", "Price (R$)"), ("unit_freight", "Freight (R$)"),
                             ("unit_weight_g", "Weight (g)"), ("length_cm", "Length (cm)"),
                             ("width_cm", "Width (cm)"), ("height_cm", "Height (cm)")):
            values[field] = st.number_input(label, min_value=0.0, value=item.get(field),
                                            key=prefix+field, placeholder="Unknown")
    if back or forward or append or delete:
        drafts[index] = values
        if append:
            drafts.append({})
            index = len(drafts)-1
        elif delete:
            drafts.pop(index)
            index = min(index, len(drafts)-1)
            st.session_state["item_revision"] = st.session_state.get("item_revision", 0) + 1
        else:
            index += 1 if forward else -1
        st.session_state["item_index"] = index
        st.rerun()
    return [*drafts[:index], values, *drafts[index+1:]]


def assessment():
    generation = st.session_state.get("generation", 0)
    mode = st.session_state.get("input_mode", "Single order")
    single, batch, session = st.columns([1, 1, 1], vertical_alignment="center")
    session.caption(f"Session · {len(st.session_state.get('unified_orders', []))} orders")
    for column, label in ((single, "Single order"), (batch, "CSV upload")):
        column.button(label, key=f"mode_{label}", width="stretch",
                      type="primary" if mode == label else "secondary",
                      on_click=set_state, args=("input_mode", label))
    if mode == "CSV upload":
        csv_panel(generation)
        return

    with st.form(f"unified_assessment_{generation}"):
        st.markdown("#### Order details & schedule")
        a, b, c, d = st.columns(4)
        reference = a.text_input("Order reference :red[*]", placeholder="ORD-001", key=f"ref_{generation}")
        area = b.text_input("Area or city", placeholder="Optional", key=f"area_{generation}")
        customer_zip = c.text_input("Customer ZIP :red[*]", placeholder="20040", key=f"zip_{generation}")
        customer_state = d.selectbox("Customer state :red[*]", STATES, index=STATES.index("RJ"),
                                     key=f"state_{generation}")
        a, b, c, d = st.columns(4)
        purchase_day = a.date_input("Purchase date :red[*]", value=date(2018, 4, 20), key=f"pd_{generation}")
        purchase_time = b.time_input("Purchase time :red[*]", value=time(10, 30), key=f"pt_{generation}")
        approval_day = c.date_input("Approval date :red[*]", value=date(2018, 4, 20), key=f"ad_{generation}")
        approval_time = d.time_input("Approval time :red[*]", value=time(12), key=f"at_{generation}")
        number = st.session_state.get("item_index", 0) + 1
        count = len(st.session_state.get("item_drafts", [{}]))
        st.markdown(f"**Item {number} of {count}** · One product per item. ZIPs use 5 or 8 digits.")
        items = item_fields(generation)
        a, b = st.columns([1, 1], vertical_alignment="bottom")
        promised = a.date_input("Promised delivery date :red[*]", value=date(2018, 4, 27),
                               key=f"due_{generation}")
        submitted = b.form_submit_button("Assess order", type="primary", width="stretch")
    if submitted:
        header = {
            "order_reference": reference, "area": area, "customer_zip": customer_zip,
            "customer_state": customer_state,
            "order_purchase_timestamp": datetime.combine(purchase_day, purchase_time).isoformat(),
            "order_approved_at": datetime.combine(approval_day, approval_time).isoformat(),
            "order_estimated_delivery_date": promised.isoformat(),
        }
        st.session_state["item_drafts"] = items
        add_orders([(header, items)])
        st.rerun()


def csv_panel(generation):
    with st.container(key="csv_panel"):
        st.markdown("#### Batch assessment")
        sample = ROOT / "docs/REPORT/demo_orders.csv"
        if st.button("Try 24 sample orders", disabled=bool(st.session_state.get("unified_orders")),
                     help="Available in an empty session. The sample contains fictional orders."):
            assess_csv(sample)
        example = {
            "order_reference": "ORD-002", "order_purchase_timestamp": "2018-04-20T10:30:00",
            "order_approved_at": "2018-04-20T12:00:00",
            "order_estimated_delivery_date": "2018-04-27", "customer_zip": "20040",
            "customer_state": "RJ", "area": "Rio de Janeiro",
            "seller_reference": "Seller-1", "seller_zip": "01001", "seller_state": "SP",
            "quantity": 1, "category": "computers", "unit_price": 100,
            "unit_freight": 15, "unit_weight_g": 500,
            "length_cm": 20, "width_cm": 10, "height_cm": 5,
        }
        template = pd.DataFrame([example], columns=[*UNIFIED_COLUMNS, "area"])
        st.download_button("Download itemized template", template.to_csv(index=False),
                           "dastak_orders.csv", "text/csv", on_click="ignore")
        st.caption("Repeat the order header for each item. ZIP values should retain leading zeros.")
        upload = st.file_uploader("Upload orders CSV", type=["csv"], key=f"csv_{generation}")
        if upload is not None and st.button("Assess CSV", type="primary"):
            assess_csv(upload)


def assess_csv(source):
    try:
        frame = pd.read_csv(source, dtype=str, keep_default_na=False)
        orders, errors = group_csv(frame)
        add_orders(orders)
        st.session_state["input_notice"]["errors"].extend(errors)
        st.rerun()
    except (OSError, ValueError, pd.errors.ParserError, UnicodeError) as exc:
        st.toast(str(exc), icon="⚠️", duration="long")


def latest_result(rows):
    with st.container(key="result_card"):
        st.subheader("Latest result")
        ref = st.session_state.get("latest_ref")
        latest = next((r for r in rows if r["Order"] == ref), None)
        if latest is None:
            st.html('<div class="empty-state" role="status">Assess an order to see its score and daily review priority.</div>')
            return
        ranked = rank_preview(rows, st.session_state.get("daily_capacity", 20))
        row = ranked.loc[ranked.Order == ref].iloc[0]
        total = int((ranked.Approved == row.Approved).sum())
        score = latest["Score"]
        st.text(ref)
        st.caption("Risk score")
        st.markdown(f'<div class="d-score">{score:.1%}</div>'
                    f'<div class="d-meter"><i style="width:{min(score / .2, 1):.2%}"></i></div>'
                    '<div class="d-scale">0% <span>20% or more</span></div>',
                    unsafe_allow_html=True)
        st.write(f'Class at 0.5 threshold · **{latest["Class at 0.5"]}**')
        priority = "Review today" if row["Review"] == "For review" else "Outside daily budget"
        st.markdown(f'<span class="d-badge">{priority}</span>', unsafe_allow_html=True)
        st.metric("Daily rank", f'{row["Rank"]} of {total}')
        distance = latest["Distance km"]
        distance_label = "Mean mapped distance" if latest.get("Missing coordinates") else "Straight-line distance"
        st.write(f'{distance_label} · {distance} km' if distance is not None
                 else "Straight-line distance · Unknown")
        items, sellers = latest["Items"], latest["Sellers"]
        st.caption(f'{latest["Customer state"]} · {latest["Promise days"]} promised days · '
                   f'{items} item{"s" if items != 1 else ""} · {sellers} seller{"s" if sellers != 1 else ""}')
        coverage = latest["Location coverage"]
        if latest.get("Missing coordinates"):
            coverage += " · " + latest["Missing coordinates"]
        st.caption(coverage)
        st.caption("Rank compares orders approved on the same day. Scores are uncalibrated.")


@st.fragment
def queue(rows):
    if not rows:
        st.html('<div class="empty-state" role="status">Assess an order or upload a CSV first.</div>')
        return
    generation = st.session_state.get("generation", 0)
    limit, pagination, scope = st.columns([2, 2, 1.5], vertical_alignment="center")
    capacity = limit.slider("Daily review capacity", 1, 100,
                         st.session_state.get("daily_capacity", 20), key=f"capacity_{generation}")
    st.session_state["daily_capacity"] = capacity
    size = pagination.select_slider("Rows per page", options=[5, 10, 20, 50], value=10,
                            key=f"page_size_{generation}")
    budget = scope.toggle("Within review budget only", key="budget_only")
    ranked = rank_preview(rows, capacity)
    a, b, c, d = st.columns(4)
    day = a.selectbox("Approval date", ["All", *sorted(ranked.Approved.unique(), reverse=True)])
    state = b.selectbox("Customer state", ["All", *sorted(ranked["Customer state"].unique())])
    area = c.selectbox("Area", ["All", *sorted(ranked.Area.unique())])
    search = d.text_input("Search reference")
    filtered = ranked.copy()
    for column, value in [("Approved", day), ("Customer state", state), ("Area", area)]:
        if value != "All":
            filtered = filtered.loc[filtered[column] == value]
    if search:
        filtered = filtered.loc[filtered.Order.str.contains(search, case=False, regex=False)]
    if budget:
        filtered = filtered.loc[filtered.Review == "For review"]
    reviewed = set(st.session_state.get("unified_reviewed", []))
    filtered = filtered.assign(Status=filtered.Order.map(
        lambda ref: "Reviewed" if ref in reviewed else "Pending"
    ))
    signature = (day, state, area, search, size, capacity, tuple(filtered.Order))
    if st.session_state.get("unified_filter") != signature:
        st.session_state["unified_filter"] = signature
        st.session_state["unified_page"] = 0
    pages = max(1, (len(filtered) + size - 1) // size)
    page = min(st.session_state.get("unified_page", 0), pages - 1)
    visible = filtered.iloc[page * size:(page + 1) * size].copy()
    visible["Risk"] = visible.Score.map("{:.1%}".format)
    columns = ["Rank", "Order", "Approved", "Risk", "Review", "Status", "Class at 0.5",
               "Distance km", "Location coverage"]
    if st.session_state.get("show_all_columns"):
        columns.extend(["Area", "Customer state", "Items", "Sellers", "Promise days"])
    with st.container(key="queue_table"):
        table = visible[columns].to_html(index=False, escape=True, border=0, classes="review-grid")
        st.html(table)
    left, mid, right = st.columns([1, 2, 1])
    left.button("Previous", disabled=page == 0, on_click=change_page, args=(-1,))
    mid.caption(f"Page {page + 1} of {pages} · {len(filtered)} orders")
    right.button("Next", disabled=page >= pages - 1, on_click=change_page, args=(1,))
    safe = filtered.copy()
    for col in ("Order", "Area"):
        safe[col] = safe[col].map(
            lambda s: "'" + s if s.lstrip()[:1] in ("=", "+", "-", "@") else s
        )
    pick, action, export = st.columns([2, 1, 1], vertical_alignment="bottom")
    export.download_button("Export CSV", safe.to_csv(index=False), "review_queue.csv",
                           "text/csv", on_click="ignore", width="stretch")
    if not filtered.empty:
        ref = pick.selectbox("Review an order", filtered.Order.tolist())
        if action.button("Undo review" if ref in reviewed else "Mark reviewed", width="stretch"):
            reviewed.symmetric_difference_update([ref])
            st.session_state["unified_reviewed"] = sorted(reviewed)
            st.rerun(scope="fragment")
    with st.popover("Session controls"):
        st.toggle("Show all columns", key="show_all_columns")
        if st.checkbox("Confirm clearing the session") and st.button("Clear session queue"):
            for key in ("unified_orders", "unified_scores", "unified_reviewed", "latest_ref"):
                st.session_state.pop(key, None)
            st.rerun()


def change_page(delta):
    st.session_state["unified_page"] = max(0, st.session_state.get("unified_page", 0) + delta)


@st.cache_data(show_spinner=False, max_entries=2)
def comparison_metrics(artifact_version):
    """Reuse the validated comparison until a model or its metadata changes."""
    return {label: model_metrics(label) for label in MODEL_SPECS}


def insights(name):
    paths = (
        "experiments/logistics_das041/metrics.json",
        "experiments/logistics_das061/metrics.json",
        "experiments/logistics_das061_diagnostics/diagnostics.json",
        "experiments/logistics_das061_diagnostics/preview_manifest.json",
        "experiments/logistics_das061_diagnostics/time_geo_preview.joblib",
        "prepared/logistics_das061/manifest.json",
    )
    version = tuple((ROOT / "artifacts" / path).stat().st_mtime_ns for path in paths)
    metrics_by_model = comparison_metrics(version)
    m = metrics_by_model[name]
    a, b, c, d = st.columns(4)
    a.metric("Known late selected", m["reviewed_known_late"])
    b.metric("Conditional recall", f'{m["conditional_recall"]:.2%}')
    c.metric("Average precision", f'{m["known_average_precision"]:.4f}')
    d.metric("Brier score", f'{m["known_brier"]:.5f}')
    st.caption(f'April–May 2018 validation · {m["reviewed"]:,} review slots')
    st.write(f'Observed yield {m["observed_yield"]:.2%} · '
             f'{m["reviewed_unknown"]} reviewed outcomes unknown')
    st.caption("Precision and recall use known outcomes. Unknowns still consume review slots.")
    comparisons = pd.DataFrame([
        {"Model": label, "Known late selected": metrics["reviewed_known_late"],
         "AP": metrics["known_average_precision"], "Brier": metrics["known_brier"]}
        for label, metrics in metrics_by_model.items()
    ])
    maximum = max(1, int(comparisons["Known late selected"].max()))
    bars = "".join(
        f'<div class="d-bar"><span>{escape(str(row["Model"]))}</span>'
        f'<div class="d-meter"><i style="width:{row["Known late selected"] / maximum:.2%}"></i></div>'
        f'<b>{row["Known late selected"]}</b></div>'
        for row in comparisons.to_dict("records")
    )
    st.markdown('<div class="d-comparison"><h4>Known late orders selected</h4>'
                + bars + "</div>", unsafe_allow_html=True)
    if st.button("Compare all metrics", key="compare_metrics"):
        compare_metrics(comparisons)


@st.dialog("Model comparison", width=680)
def compare_metrics(comparisons):
    table = comparisons.to_html(index=False, border=0, classes="metrics-grid",
                                float_format=lambda value: f"{value:.5f}")
    st.html('<div class="metrics-summary">April–May 2018 validation · 20 reviews per day maximum</div>' + table)


def reset_workspace():
    generation = st.session_state.get("generation", 0) + 1
    for key in ("unified_orders", "unified_scores", "unified_reviewed", "latest_ref",
                "item_drafts", "item_index", "item_revision", "input_notice", "unified_filter", "unified_page", "daily_capacity"):
        st.session_state.pop(key, None)
    st.session_state["generation"] = generation
    st.session_state["workspace"] = "Order assessment"
    st.session_state["input_mode"] = "Single order"


@st.dialog("Reset workspace?")
def confirm_reset():
    st.write("This clears the session queue, review marks and form entries.")
    cancel, confirm = st.columns(2)
    if cancel.button("Cancel", width="stretch"):
        st.rerun()
    if confirm.button("Reset session", type="primary", width="stretch"):
        reset_workspace()
        st.rerun()


dark = st.session_state.get("dark_mode", False)
view = st.session_state.get("workspace", "Order assessment")
apply_theme(dark)

views = ("Order assessment", "Review queue", "Model insights")
with st.sidebar:
    st.markdown("### Order Workspace")
    st.caption("Research preview · Scores are uncalibrated")
    if "DASTAK_ZIP_LOOKUP" in environ:
        st.caption("ZIP medians derived from [Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) "
                   "· [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/)")
    for label in views:
        st.button(label, key=f"nav_{label}", width="stretch",
                  type="primary" if view == label else "secondary",
                  on_click=set_state, args=("workspace", label))

    model_name = st.selectbox("Scoring model", list(MODEL_SPECS), key="unified_model")
    st.caption(MODEL_SPECS[model_name][1])
    with st.popover("About", width="stretch"):
        st.write("Seller assignment timing is unverified. ZIP distances are straight-line estimates.")
        st.write("Only full-feature models use order totals and product details.")
    reset = st.button("Reset", key="reset_button", width="stretch")

if reset:
    confirm_reset()

with st.container(key="mobile_nav"):
    navigation = st.columns(3, gap="small")
    for column, label, short in zip(navigation, views, ("Assess", "Queue", "Insights"), strict=True):
        column.button(short, key=f"mobile_{short}", width="stretch",
                  type="primary" if view == label else "secondary",
                  on_click=set_state, args=("workspace", label))

with st.container(key="workspace_header"):
    heading, guide, switch = st.columns([7, 1, 1], vertical_alignment="center")
    heading.title(view)
    guide.markdown(
        '<div class="workspace-help"><details><summary aria-label="How to use Dastak" '
        'aria-controls="workspace-instructions">i</summary></details>'
        '<div id="workspace-instructions" class="help-panel"><strong>How to use Dastak</strong>'
        '<p>Dastak ranks approved orders by late-delivery risk so you can decide which to review first.</p>'
        '<ol><li>Enter an order or choose CSV upload and try the 24 sample orders.</li>'
        '<li>Open Review queue and set your daily capacity. Rank 1 has the highest score that day.</li>'
        '<li>Mark orders reviewed or export the list. Model insights compares historical results.</li></ol>'
        '<p>Scores are uncalibrated. The queue lasts only for this session.</p></div></div>',
        unsafe_allow_html=True,
    )
    switch.button("Toggle theme", key="theme_switch", on_click=toggle_theme,
                  help="Switch between light and dark mode")

@st.dialog("Orders requiring attention")
def show_errors(errors):
    st.dataframe(pd.DataFrame(errors, columns=["Order", "Reason"]), hide_index=True)
    if st.button("Dismiss"):
        st.rerun()



notice = st.session_state.pop("input_notice", None)
if notice:
    if notice["count"]:
        st.toast(f'Added {notice["count"]} order(s) to the session.', icon="✅")
    if notice["errors"]:
        if len(notice["errors"]) == 1:
            order, reason = notice["errors"][0]
            st.toast(f"{order} · {reason}", icon="⚠️", duration="long")
        else:
            show_errors(notice["errors"])

try:
    rows = scored_orders(model_name)
except (OSError, ValueError, KeyError) as exc:
    st.toast(f"Scoring failed · {exc}", icon="⚠️", duration="long")
    rows = []

if view == "Order assessment":
    form, result = st.columns([2, 1], gap="medium")
    with form:
        assessment()
    with result:
        latest_result(rows)
elif view == "Review queue":
    queue(rows)
else:
    insights(model_name)
