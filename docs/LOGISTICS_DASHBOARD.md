# Unified Dastak order workspace

For a fresh clone, follow the [self-contained Docker instructions](RENDER.md). The development options below use local training artifacts.

## Docker Compose with local assets

Use Docker Desktop with Linux containers. Start in the repository root.
The image contains the application, SQL, Python dependencies, branding and
Streamlit settings. Compose mounts 14 local files read-only. The required
paths are listed in [compose.yaml](../compose.yaml). Keep the trusted model
files, metrics, manifests and Olist geolocation CSV at those paths.
A fresh clone needs these local assets. The container scores locally and
requires no database connection or credentials.

~~~powershell
docker compose config --quiet
docker compose up --build -d --wait
docker compose ps
~~~

Open [the container dashboard](http://127.0.0.1:8512). The host port is bound
to loopback. Streamlit listens on port 8501 inside the container. The health
check tests the server. To verify scoring, upload [the demo CSV](REPORT/demo_orders.csv)
with Time + geography selected. Expect 24 orders, DEMO-19 at rank one and
20 orders in budget at the default capacity. Model insights should show 93
known late selections from historical validation.

Use `docker compose logs --tail 50 dashboard` to inspect startup errors.
Use `docker compose stop` to stop the app and `docker compose start` to resume.
Rebuild after changing the source. The frozen model checks exact file bytes
and package versions, so line-ending changes can cause integrity failures.

## Launch with the local Python environment

Run from the repository root in PowerShell:

```powershell
$env:PYTHONPATH = 'src;.'
.\.venv\Scripts\python.exe -m streamlit run dashboard/app.py --server.port 8511
```

Open http://127.0.0.1:8511. Keep the local ZIP lookup at
`data/raw/olist_geolocation_dataset.csv`. The default geography preview uses
`artifacts/prepared/logistics_das061/manifest.json` and
`artifacts/experiments/logistics_das061_diagnostics/`. The dashboard checks
the model hash, preparation manifest and feature source hashes before scoring.
The full models use `artifacts/experiments/logistics_das041/` and
`artifacts/experiments/logistics_das061/`. The time-only comparison uses
`artifacts/models/dastak_logistic_v1/`.

On the reused April–May 2018 validation queue, the DAS-061 geography preview
selected 93 known late orders in 1,160 slots (8.02% observed yield). Its
conditional recall was 33.45%, average precision 0.09271 and Brier score
0.02495. See the [independent evaluation guide](INDEPENDENT_EVALUATION.md).

The header uses the supplied logo.png. Its transparent margins are cropped for display, and a square mark is used for the browser tab. The original image remains unchanged.

## Navigation and session controls

Use the sidebar on desktop or the bottom navigation on mobile. Open the
sidebar menu for the scoring model, About and reset controls. Click the logo to open or close the sidebar. Hover over the information icon for help. Click, tap or press Enter on the focused icon to keep it open. The theme switch stays in the header. Submission feedback appears in popups.
Large desktop layouts keep the assessment and queue fixed. The queue table scrolls internally. Insights and smaller screens allow page scrolling.
Choose Single order or CSV upload. The result card shows the full score
as a percentage. The bar fills at 20% and the diagnostic class uses 50%.
Review priority follows the daily rank and capacity. Confirming reset
clears orders, review marks and form entries while keeping the theme and model.

## Order assessment

Enter purchase and approval timestamps, promised delivery date, customer ZIP
and state, an optional area, and items. Red asterisks mark required fields. Each item row contains a seller
reference, seller ZIP and state, quantity, category, unit price, unit freight,
unit weight and dimensions. Use Add item for another product or seller. Previous and Next switch items. Open Product details for optional values. Product
measurements and monetary values are per unit. Missing optional values remain
missing for the model's fitted imputer.

The recommended time + geography preview uses time, customer state, distances,
coverage and cross-state fraction. The full models also use order and product
features. **Full logistic · robust preprocessing (experimental)** is a
separately saved candidate that caps item counts using training data and does
not scale binary missingness or clipping flags. It is not a calibrated
probability model and has not been independently evaluated. Time-only v1 uses
the three timestamps. Category names should match the training categories.
Unseen categories are handled by the fitted encoder.

## CSV

In an empty session, select **Try 24 sample orders** to load the built-in synthetic CSV. For your own data, download the itemized template in the assessment workspace. Repeat the order
header on each item row. Rows sharing an order reference must have identical
headers and area. Keep ZIPs as text to preserve leading zeros. The previous
single-seller template is also accepted.

## Queue and insights

The queue ranks all session orders by approval day and selected model before
applying filters. Switching models recalculates the entire queue with that
model. Adjust daily capacity, filter by date, area or state, search, paginate,
mark reviewed and export the filtered list. Session controls can clear the queue.
The compact queue shows rank, reference, approval date, score, review decision, status, class, distance and coverage. Use **Session controls → Show all columns** for the remaining details. The insights view shows saved validation metrics for the selected model.

## Location coverage

The mapped count uses quantities. A unit counts only when the customer and
seller ZIP prefixes both have coordinates. Missing ZIPs are shown in the
latest result. The mean distance uses only mapped units. A zero distance can
occur when both prefixes share the same coordinates.

## Limitations

The hosted and local workspaces use the same research pipeline. ZIP distances use straight-line distances
between median coordinates. Seller assignment timing and location revisions are
unverified. States are entered by the user and are not checked against ZIPs.
The score is uncalibrated. The displayed class uses a 0.5 diagnostic threshold
and review priority uses daily rank. Session data is not persisted after the
Streamlit session ends. The frozen v1 artifact remains available as a comparison model.
