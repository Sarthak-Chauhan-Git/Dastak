# Unified Dastak order workspace

## Launch

Run from the repository root in PowerShell:

```powershell
$env:PYTHONPATH = 'src;.'
.\.venv\Scripts\python.exe -m streamlit run dashboard/app.py --server.port 8511
```

Open http://127.0.0.1:8511. Ensure data/raw/olist_geolocation_dataset.csv and the trusted artifacts under artifacts/experiments/logistics_das041, artifacts/experiments/logistics_das042_final and artifacts/models/dastak_logistic_v1 are present. The workspace loads trusted local model artifacts
from DAS-041 and DAS-042. It scores locally without a separate API process.

The header uses the supplied logo.png. Its transparent margins are cropped for display, and a square mark is used for the browser tab. The original image remains unchanged.

## Navigation and session controls

Use the sidebar on desktop or the bottom navigation on mobile. Open the
sidebar menu for the scoring model, About and reset controls. Click the logo to open or close the sidebar. The theme switch stays in the header. Submission feedback appears in popups.
At 1100 × 660 or larger, the workspace stays fixed and long queues scroll
inside the table. Smaller windows allow page scrolling.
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

Download the itemized template in the assessment workspace. Repeat the order
header on each item row. Rows sharing an order reference must have identical
headers and area. Keep ZIPs as text to preserve leading zeros. The previous
single-seller template is also accepted.

## Queue and insights

The queue ranks all session orders by approval day and selected model before
applying filters. Switching models recalculates the entire queue with that
model. Adjust daily capacity, filter by date, area or state, search, paginate,
mark reviewed and export the filtered list. Session controls can clear the queue.
The insights view shows saved validation metrics for the selected model.

## Location coverage

The mapped count uses quantities. A unit counts only when the customer and
seller ZIP prefixes both have coordinates. Missing ZIPs are shown in the
latest result. The mean distance uses only mapped units. A zero distance can
occur when both prefixes share the same coordinates.

## Limitations

This is a local research workspace. ZIP distances use straight-line distances
between median coordinates. Seller assignment timing and location revisions are
unverified. States are entered by the user and are not checked against ZIPs.
The score is uncalibrated. The displayed class uses a 0.5 diagnostic threshold
and review priority uses daily rank. Session data is not persisted after the
Streamlit session ends. The frozen v1 artifact remains available as a comparison model.
