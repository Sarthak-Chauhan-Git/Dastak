"""Lightweight light and dark styling for the Dastak workspace."""

from base64 import b64encode
from functools import lru_cache
from io import BytesIO
from pathlib import Path
from urllib.parse import quote

import streamlit as st

from dashboard.branding import load_brand_images


def _cursor(light, mid, dark, fallback="default"):
    """Build a borderless, two-faced cursor with a shaded underside."""
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="30" height="30" viewBox="0 0 30 30">'
        f'<path d="M3 2L27 12L16 16L12 27Z" transform="translate(1.5 2)" fill="{dark}"/>'
        f'<path d="M3 2L27 12L16 16Z" fill="{light}"/>'
        f'<path d="M3 2L16 16L12 27Z" fill="{mid}"/></svg>'
    )
    return f'url("data:image/svg+xml,{quote(svg, safe="")}") 3 2, {fallback}'


_CSS = """
@import url("https://fonts.googleapis.com/css2?family=Alatsi&family=Instrument+Sans:wght@400;500;600;700&family=Red+Hat+Mono:wght@500;700&display=swap");
.stApp, .stApp p, .stApp input, .stApp button {font-family:"Instrument Sans",sans-serif; color:var(--ink);}
.stApp {background: radial-gradient(ellipse at 90% 0%,var(--blob1),transparent 55%),
    radial-gradient(ellipse at 0% 100%,var(--blob2),transparent 50%),var(--bg);}
.stApp h1, .stApp h2, .stApp h3, .stApp h4 {font-family:Alatsi,sans-serif; font-weight:400; padding:.1rem 0;}
[data-testid="stHeader"] {background:transparent; pointer-events:none;}
[data-testid="stHeader"] button {pointer-events:auto;}
[data-testid="stHeader"] button {color:var(--ink);background:var(--sheet);border-radius:8px;}
[data-testid="stSidebar"] {background:var(--sheet);border-right:1px solid var(--line);}
[data-testid="stSidebar"] [data-testid="stSidebarContent"] {padding:0 .25rem;}
[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {gap:.55rem;}
[data-testid="stSidebar"] [class*="st-key-nav_"] button {justify-content:flex-start;}
.st-key-reset_button button {background:var(--danger);color:var(--danger-ink);}
.st-key-mobile_nav {display:none!important;}
.block-container {max-width:1440px; width:100%; padding:3rem 1.6rem 2rem;}
.block-container [data-testid="stVerticalBlock"] {gap:.65rem;}
.stElementContainer:has(style) {display: none;}
[data-testid="stMarkdownContainer"] {margin-bottom: 0;}
[data-testid="stMarkdownContainer"] p, [data-testid="stWidgetLabel"] p,
[data-testid="stCaptionContainer"], h1, h2, h3, h4 {color: var(--ink);}
[data-testid="stForm"], .st-key-csv_panel, .st-key-result_card,
.d-comparison {background: var(--glass); border: 1px solid var(--rim);
    border-radius: 18px; box-shadow: 0 8px 22px var(--shadow);}
[data-testid="stMetric"] {background:var(--sheet); border:1px solid var(--line);
    border-radius:12px; padding:1rem;}
[data-testid="stMetricValue"] {font-family:"Red Hat Mono",monospace; color:var(--accent);}
.d-scale {display:flex;justify-content:space-between;color:var(--muted);font-size:.8rem;}
.d-badge {background:var(--danger);color:var(--danger-ink);padding:.35rem .8rem;border-radius:99px;}
.st-key-result_card .d-meter i {background:var(--risk);}

.st-key-result_card, .st-key-csv_panel, .d-comparison {padding: 1.1rem 1.3rem;}
[data-testid="stForm"] {padding: 1rem 1.3rem;}
.d-score {font-family:Alatsi,sans-serif;font-size: clamp(3rem, 6vw, 5rem); line-height: 1.2; font-weight: 750;
    color: var(--risk); font-variant-numeric: tabular-nums;}
.d-meter {height: 10px; border-radius: 9px; background: var(--line); overflow: hidden;}
.d-meter i {display: block; height: 100%; border-radius: 9px;
    background: linear-gradient(90deg, #a78bfa, #6d28d9);}
.d-bar {display: grid; grid-template-columns: minmax(110px, 1fr) 2fr 2rem;
    gap: .7rem; align-items: center; margin: .7rem 0; font-size: .9rem;}
[data-testid="stTextInputRootElement"], [data-testid="stDateInputField"],
[data-testid="stTimeInputTimeDisplay"], [data-testid="stSelectbox"] [role="group"],
[data-testid="stFileUploaderDropzone"], [role="listbox"] {
    background: var(--field); color: var(--ink); border-color: var(--line);}
[data-testid="stPopoverBody"], [data-baseweb="popover"] > div, [data-baseweb="calendar"] {
    background: var(--sheet) !important; color: var(--ink) !important;}
button[data-testid^="stBaseButton"] {border-radius: 11px !important;
    border-color: var(--rim) !important;}
button[data-testid^="stBaseButton-primary"] {
    background: var(--primary) !important;
    color: var(--on-primary) !important; border-color: transparent !important;}
button[data-testid^="stBaseButton-primary"] p {color:inherit!important;}
[data-testid="stDataFrame"] {filter:var(--grid);}
[data-testid="stSelectbox"] [role="group"] *, [data-testid="stTimeInput"] *,
[data-testid="stDateInput"] *, [role="listbox"] * {color:var(--ink);}
[data-testid="stDialog"] [role="dialog"] {background:var(--sheet);}
.st-key-theme_switch {position:relative;z-index:2;pointer-events:auto;}
.st-key-theme_switch button, .st-key-reset_button button {min-height: 38px;}
button:focus-visible, input:focus-visible {outline: 2px solid var(--accent); outline-offset: 2px;}

.st-key-workspace_header [data-testid="stHorizontalBlock"] {flex-wrap:nowrap!important;}
.st-key-workspace_header [data-testid="stColumn"] {min-width:0!important;}

.st-key-workspace_header [data-testid="stColumn"]:last-child {flex:0 0 76px!important;}
.st-key-workspace_header [data-testid="stColumn"]:nth-child(2) {flex:0 0 32px!important;}
.st-key-workspace_header {position:relative;z-index:4;}
.workspace-help {position:relative;display:flex;justify-content:center;}
.workspace-help summary {display:grid;place-items:center;width:30px;height:30px;
    list-style:none;border-radius:50%;border:1px solid var(--line);background:var(--glass);
    color:var(--accent);font:600 1rem Georgia,serif;cursor:pointer;}
.workspace-help summary::-webkit-details-marker {display:none;}
.workspace-help summary:focus-visible {outline:2px solid var(--accent);outline-offset:3px;}
.workspace-help:is(:hover,:has(details[open])) summary {background:var(--primary);color:var(--on-primary);}
.workspace-help .help-panel {position:absolute;top:100%;right:-90px;z-index:5;
    width:min(365px,calc(100vw - 2rem));padding:1rem 1.2rem;border:1px solid var(--line);
    border-radius:16px;box-shadow:0 10px 32px var(--shadow);background:var(--sheet);
    font-size:.9rem;line-height:1.45;color:var(--ink);max-height:calc(100dvh - 100px);overflow:auto;}
.workspace-help .help-panel p {margin:.55rem 0 0;}
.workspace-help .help-panel ol {margin:.6rem 0;padding-left:1.2rem;}
.workspace-help .help-panel li {margin:.35rem 0;}
.workspace-help .help-panel {display:none;}
.workspace-help:is(:hover,:has(details[open])) .help-panel {display:block;}
@media (max-width:600px) {
    .st-key-workspace_header [data-testid="stHorizontalBlock"] {gap:.45rem;}
    .workspace-help .help-panel {right:-82px;}
}
.st-key-workspace_header h1 {font-size:clamp(1.4rem,2.5vw,2.2rem);}
.stApp .st-key-theme_switch button:not(:disabled) {width:76px;height:38px;position:relative;
    border-radius:30px!important;border:1px solid var(--line)!important;
    background:linear-gradient(125deg,var(--rim),var(--glass))!important;backdrop-filter:blur(10px);
    box-shadow:inset 0 1px 2px #ffffff88,0 4px 15px var(--shadow);}
.st-key-theme_switch button p {font-size:0;}
.st-key-theme_switch button::before {content:var(--symbol);position:absolute;display:grid;
    place-items:center;left:3px;top:2px;width:32px;height:32px;border-radius:50%;
    background:linear-gradient(135deg,#a78bfa,#5b21d6);color:white;font-size:20px;
    box-shadow:0 2px 6px #42168366;transform:translateX(var(--shift));
    transition:transform .24s cubic-bezier(.2,.8,.2,1);}
@media (min-width:1100px) and (min-height:660px) {
    [data-testid="stMain"]:not(:has(.d-comparison)) {overflow:hidden!important;}
    .block-container {padding: .65rem 1.5rem .5rem;}
    .block-container [data-testid="stVerticalBlock"] {gap:.45rem;}
    [data-testid="stForm"] {padding:.65rem 1rem;}
    .st-key-result_card {padding:.85rem 1rem;}
    .st-key-result_card [data-testid="stMetric"] {padding:.5rem .8rem;}
    .d-score {font-size:3.5rem;}
    .st-key-queue_table {max-height:calc(100dvh - 390px);overflow:auto;}
    .d-comparison {padding:.6rem 1rem;}
    .d-bar {margin:.45rem 0;}
    [data-testid="stMetric"] {padding:.7rem;}
}
@media (max-width: 600px) {

    .st-key-workspace_header h1 {font-size:1.1rem;}
}
[data-testid="stSidebarHeader"] {justify-content:flex-start!important;padding-left:1.3rem;}
[data-testid="stSidebarCollapseButton"] {opacity:1!important;visibility:visible!important;
    margin:0 auto 0 0!important;}
button[aria-label$="sidebar"] {
    position:relative; width:112px!important; height:42px!important;
    opacity:1!important; background:transparent!important; border:0!important;
    transition:background-color .22s ease, transform .18s ease;
}
button[aria-label$="sidebar"]::before {
    content:""; position:absolute; inset:0; pointer-events:none;
    background:var(--logo) center / 100px auto no-repeat;
    transition:opacity .18s ease, transform .26s ease;
}
button[aria-label$="sidebar"] > * {
    opacity:0; transform:translateX(8px) scale(.8);
    transition:opacity .2s ease, transform .26s ease;
}
button[aria-label="Expand sidebar"] > * {transform:translateX(-8px) scale(.8);}
button[aria-label$="sidebar"]:is(:hover,:focus-visible) {background:var(--field)!important;}
button[aria-label$="sidebar"]:is(:hover,:focus-visible)::before {opacity:0;transform:scale(.88);}
button[aria-label$="sidebar"]:is(:hover,:focus-visible) > * {opacity:1;transform:none;}
button[aria-label$="sidebar"]:active {transform:scale(.96);}
.st-key-workspace_header {transition:padding-left .28s ease;}
.stApp:has(button[aria-label="Expand sidebar"]) .st-key-workspace_header {padding-left:120px;}
.st-key-budget_only label {padding:.6rem 1rem;border-radius:24px;border:1px solid var(--rim);
    background:linear-gradient(120deg,var(--glass),var(--rim));backdrop-filter:blur(10px);
    box-shadow:0 5px 14px var(--shadow);}
.st-key-budget_only label > div:first-of-type {background:var(--line)!important;
    box-shadow:inset 0 1px 4px #32155233;border-radius:20px;}
.st-key-budget_only label:has(input:checked) > div:first-of-type {background:#7647dd!important;}
.st-key-budget_only label > div:first-of-type > div {background:white!important;
    box-shadow:0 2px 4px #32155240;}
.review-grid,.metrics-grid {width:100%;border-collapse:separate;border-spacing:0;
    background:var(--glass);color:var(--ink);font-size:.85rem;text-align:left;}
.review-grid th,.metrics-grid th {background:var(--field);color:var(--muted);font-weight:600;}
.review-grid td,.review-grid th,.metrics-grid td,.metrics-grid th {padding:.55rem .45rem;
    border-bottom:1px solid var(--line);overflow-wrap:anywhere;}
.review-grid th {position:sticky;top:0;z-index:1;text-align:left;}
.review-grid :is(th,td) {white-space:nowrap;padding:.5rem .6rem;}
.review-grid td:nth-child(4) {color:var(--risk);font-weight:700;}
.review-grid td:nth-child(2) {max-width:14rem;white-space:normal;}
.review-grid tr:hover td {background:var(--field);}
.st-key-queue_table {border-radius:14px;border:1px solid var(--line);overflow:auto;
    scrollbar-width:none;min-height:74px;}
.st-key-queue_table::-webkit-scrollbar {display:none;}
.st-key-queue_table [data-testid="stHtml"] {width:100%;}
.empty-state {background:var(--field);color:var(--ink);border:1px solid var(--line);
    padding:.9rem 1rem;border-radius:12px;line-height:1.5;}
[data-testid="stDialog"] [role="dialog"]:has(.metrics-grid) {
    max-width:calc(100vw - 2rem);max-height:90dvh;overflow-y:auto;color:var(--ink);}
[data-testid="stDialog"] [role="dialog"]:has(.metrics-grid) h2 {
    min-height:0;padding:.85rem 1.2rem;color:var(--ink);}
.metrics-grid {table-layout:fixed;}
.metrics-grid :is(td,th):not(:first-child) {overflow-wrap:normal;}
.metrics-grid td:not(:first-child) {white-space:nowrap;}
.metrics-summary {color:var(--muted);font-size:.85rem;margin-bottom:.55rem;}
.metrics-grid td,.metrics-grid th {padding:.45rem .45rem;}
.metrics-grid :is(th,td):not(:first-child) {text-align:right; font-variant-numeric:tabular-nums;}
.metrics-grid th:first-child {width:48%;text-align:left;}
.metrics-grid tbody tr:last-child td {border-bottom:0;}
@media (max-width:600px) {
    .metrics-grid td,.metrics-grid th {padding:.45rem .25rem;font-size:.76rem;}
    .metrics-grid th:first-child {width:36%;}
    .metrics-grid :is(th,td):not(:first-child) {overflow-wrap:anywhere;}
    .metrics-grid td:not(:first-child) {white-space:normal;}
    .d-bar {grid-template-columns:minmax(0,1fr) 2rem;gap:.25rem .6rem;}
    .d-bar .d-meter {grid-row:2;grid-column:1/-1;}
    .d-bar b {text-align:right;}
}
@media (min-width:1100px) and (min-height:660px) {
    .st-key-queue_table {height:clamp(150px,calc(100dvh - 445px),480px);}
    [data-testid="stForm"] [data-testid="stVerticalBlock"] {gap:.55rem;}
    [data-testid="stForm"] button p {font-size:.8rem;}
    [data-testid="stForm"] button {padding-inline:.35rem;}
    [data-testid="stForm"] [data-testid="stHorizontalBlock"] {gap:.6rem;}
}
@media (max-width:800px) {
    .stApp:has(button[aria-label="Expand sidebar"]) .st-key-workspace_header {padding-left:0;}
    .review-grid {min-width:750px;}
}
@media (pointer: fine) {
    body, body * {cursor: var(--arrow) !important;}
    body :is(input, textarea, [data-testid="stTextInputRootElement"] *,
        [data-testid="stDateInputField"] *, [data-testid="stTimeInput"] *) {
        cursor: var(--type) !important;}
    body :is(button, button *, label, summary, [role="option"], [role="slider"],
        [role="gridcell"], [data-testid="stSelectbox"] [role="group"] *,
        [data-testid="stFileUploaderDropzone"] *) {cursor: var(--hand) !important;}
    body :is(button:disabled, button:disabled *) {cursor: var(--stop) !important;}
}
@media (max-width: 800px) {
    .block-container {padding:3.1rem .9rem calc(6rem + env(safe-area-inset-bottom));}
    .st-key-mobile_nav {display:flex!important;position:fixed;bottom:0;left:0;right:0;
        z-index:90;background:var(--sheet);border-top:1px solid var(--line);
        padding:.65rem .7rem calc(.65rem + env(safe-area-inset-bottom));}
    .st-key-mobile_nav [data-testid="stHorizontalBlock"] {flex-wrap:nowrap!important;gap:.35rem!important;}
    .st-key-mobile_nav [data-testid="stColumn"] {flex:1!important;min-width:0!important;}
    .st-key-mobile_nav button {padding:.5rem .15rem;min-height:44px;}
    .st-key-result_card {padding:.8rem;}
    .block-container [data-testid="stHorizontalBlock"]:has(.st-key-result_card) {flex-direction:column-reverse;}
    .block-container [data-testid="stHorizontalBlock"]:has(.st-key-result_card) > div {width:100%!important;}

    .d-bar {grid-template-columns: minmax(90px, 1fr) 1.5fr 2rem;}
}
@media (prefers-reduced-motion: reduce) {
    *, *::before, *::after {scroll-behavior: auto !important; animation-duration: .01ms !important;
        transition-duration: .01ms !important;}
}
"""


_DARK_CSS = """
.stApp :is(h1,h2,h3,h4,pre,code), [data-testid="stText"],
[data-testid="stText"] *, [data-testid="stMetricValue"] * {color:var(--ink);}
.stApp [data-testid="stCaptionContainer"] p {color:var(--muted);}
.stApp :is([data-testid="stBaseButton-secondary"],[data-testid="stPopoverButton"],
    [data-testid="stBaseButton-secondaryFormSubmit"],[data-testid="stBaseButton-secondaryDownload"])
    {background:var(--field);color:var(--ink);border-color:var(--line)!important;}
.stApp button:not(:disabled):hover:is([data-testid^="stBaseButton-secondary"],[data-testid="stPopoverButton"])
    {background:var(--rim);color:var(--ink);}
.stApp .st-key-reset_button button {background:var(--danger);color:var(--danger-ink);}
:is([data-testid="stNumberInputContainer"],[data-testid="stNumberInputContainer"] button,
    [data-testid="stFileUploaderDropzone"],[data-testid="stFileUploaderDropzone"] button,
    [data-testid="stPopoverBody"] button) {background:var(--field);color:var(--ink);}
:is([data-testid="stPopoverBody"],[data-testid="stDialog"],[data-testid="stToast"],
    [data-testid="stAlert"],[data-testid="stFileUploaderDropzone"]) :is(p,span,small,label,h2,h3)
    {color:var(--ink);}
:is([data-testid="stToast"],[data-testid="stAlert"]) {background:var(--sheet);color:var(--ink);}
input::placeholder,textarea::placeholder {color:var(--muted)!important;opacity:1;}
[data-testid="stNumberInputContainer"] input {color:var(--ink);background:var(--field);}
[role="listbox"] [role="option"]:hover {background:var(--rim);}
[data-testid="stWidgetLabel"] span[style*="color"] {color:#ff929f!important;}
button[aria-label$="sidebar"]::before {filter:brightness(1.7);}
"""


@lru_cache(maxsize=2)
def _theme_styles(dark):
    wordmark, _ = load_brand_images(Path(__file__).resolve().parents[1] / "logo.png")
    logo = BytesIO()
    wordmark.resize((312, 100)).save(logo, format="PNG")
    logo_url = b64encode(logo.getvalue()).decode("ascii")
    colors = {
        "bg": ("#FDF7FF", "#14121B"),
        "ink": ("#1D1A24", "#E7E0EE"),
        "muted": ("#494455", "#CBC3D8"),
        "accent": ("#5B21D6", "#CEBDFF"),
        "primary": ("#4200AD", "#CEBDFF"),
        "on-primary": ("#FFFFFF", "#290072"),
        "risk": ("#B81059", "#FFB1C3"),
        "danger": ("#FFD9E0", "#8F0042"),
        "danger-ink": ("#3F0019", "#FFD9E0"),
        "glass": ("#FFFFFFED", "#211E28F5"),
        "rim": ("#E7DFF4", "#494455"),
        "line": ("#CBC3D8", "#494455"),
        "field": ("#F8F1FF", "#2B2833"),
        "sheet": ("#FFFFFF", "#1D1A24"),
        "shadow": ("#3F276E0F", "#00000040"),
        "blob1": ("#E5D6FF", "#352364"),
        "blob2": ("#FFE3EF", "#402034"),
        "grid": ("none", "invert(.9) hue-rotate(180deg)"),
    }
    variables = "".join(f"--{key}: {pair[dark]};" for key, pair in colors.items())
    variables += '--shift:36px;--symbol:"☾";' if dark else '--shift:0px;--symbol:"☀";'
    variables += f'--logo:url("data:image/png;base64,{logo_url}");'
    cursors = {
        "arrow": _cursor("#c4b5fd", "#8b5cf6", "#4c1d95"),
        "hand": _cursor("#fbcfe8", "#ec4899", "#9d174d", "pointer"),
        "type": _cursor("#f5d0fe", "#d946ef", "#86198f", "text"),
        "stop": _cursor("#e9e0ee", "#a896b5", "#5f5070", "not-allowed"),
    }
    variables += "".join(f"--{name}: {value};" for name, value in cursors.items())
    styles = _CSS + (_DARK_CSS if dark else "")
    return f"<style>:root {{{variables}}}{styles}</style>"


def apply_theme(dark):
    st.markdown(_theme_styles(dark), unsafe_allow_html=True)
