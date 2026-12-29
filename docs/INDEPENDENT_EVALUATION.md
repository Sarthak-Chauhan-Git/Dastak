
# Independent evaluation and feature availability

## Audit result — 2026-12-28

**Independent evaluation is blocked pending new data.** The local Olist orders
contain 99,441 rows and 99,281 non-null approval timestamps. Approvals range
from 2016-09-15 to 2018-09-03. No approvals occur on or after 2018-10-01.
The June–September holdout was already inspected during baseline development.
It cannot serve as fresh confirmation of the geography candidate.

A read-only PostgreSQL check confirmed the same approval range, zero approvals
after the development cutoff and matching SHA-256 hashes for all seven source
files in the logistics manifest. No new independent cohort was found in the
repository. No independent performance metrics have been produced.

## Feature availability

The source dictionary describes order_approved_at as **payment approval**.
Confirm that this matches the intended operational decision time in a real
integration. The Olist extract is a snapshot and cannot establish all as-of
availability claims.

| Feature group | Evidence | Decision |
|---|---|---|
| Purchase and approval times | Orders contain both timestamps; the dictionary describes purchase and payment approval. | Available in the extract; confirm operational cutoff and timezone. |
| Promised delivery | Dictionary says the estimate was communicated at purchase. No promise revision history is supplied. | Plausible at approval if the original promise is preserved. Verify revisions. |
| Customer state and ZIP | Customer table has state and ZIP; no address version or update timestamp. | Plausible at checkout, as-of value unverified. |
| Seller state and ZIP | Items link to seller IDs; sellers have location fields. No assignment or location update timestamp. | Unverified at approval. Keep geography candidate experimental. |
| ZIP coordinates | Geolocation has prefixes and latitude/longitude, without observation timestamps. | Approximate static lookup. Verify reference version and availability at scoring. |
| Item and product features | Item rows have price, freight and shipping limit; product rows have category and dimensions. No item creation or product version timestamp. | Unverified snapshot. Full-feature models are experimental. |
| Delivery and status | Orders contain actual delivery and status. | Labels and maturity checks only. Exclude from predictors. |
| Reviews and payments | Reviews occur after purchase; payment rows lack a reliable event timestamp for this use. | Excluded from current models. |
| Road, terrain and inventory | No route, road, terrain, stock or warehouse assignment fields. | Unavailable. ZIP distance cannot establish delivery difficulty. |

Evidence was checked against the local CSV headers, PostgreSQL schema and the
[Olist field dictionary mirror](https://github.com/aduverger/olist/blob/master/data/README.md).
The [dataset listing](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)
identifies the source. A seller location is a proxy for origin, not a verified
warehouse or route. The default model uses time and geography; product fields
are used only by the full-feature candidates.

## What a new evaluation needs

Supply a separately collected, untouched cohort with approval-time feature
snapshots and mature outcomes. Document source lineage, feature availability,
geocoding version, the label observation cutoff and how late was derived.
Late is 1 when the valid delivered calendar date exceeds the promised calendar
date, 0 when it does not, and null when the outcome is unknown. Do not fill
unknowns with zero. Retain all approved orders in the queue.

The evaluator accepts CSV or parquet with these exact columns

~~~text
order_id, order_purchase_timestamp, order_approved_at,
order_estimated_delivery_date, item_count, seller_count, total_price,
total_freight, total_weight_g, total_volume_cm3, category_count,
mean_item_distance_km, max_distance_km, distance_coverage,
cross_state_fraction, customer_state, primary_category, late, label_available_at
~~~

Use source-local timezone-naive timestamps consistently. Unknown labels have
no label_available_at. Known labels must have an availability timestamp on or
after approval and strictly before the observation cutoff. For the default
candidate, unused product/order features may be null. Prepare distance and
coverage with the same definitions as sql/08_logistics_features.sql.

The provenance JSON must include dataset_id, source_description,
independent_of_development, observation_cutoff and feature_evidence. Each
feature_evidence entry must describe actual source evidence for time, promise,
customer_location, seller_assignment, geocoding and labels. Set the independence
attestation to true only after checking lineage. A declaration alone does not
prove independence.

~~~json
{
  "dataset_id": "replace-with-real-dataset-id",
  "source_description": "Replace with collection and lineage details",
  "independent_of_development": false,
  "observation_cutoff": "2026-12-01",
  "feature_evidence": {
    "time": "Replace with evidence",
    "promise": "Replace with original-promise evidence",
    "customer_location": "Replace with as-of address evidence",
    "seller_assignment": "Replace with assignment history evidence",
    "geocoding": "Replace with reference version and availability",
    "labels": "Replace with delivery and observation policy"
  }
}
~~~

## Fixed candidate and artifact checks

The evaluator and dashboard share the DAS-061 time + geography preview.
The evaluator checks the model hash and the preparation manifest against
the current feature source hashes. It verifies that the training prior comes
from the same preparation run. The report records the experiment ID and
both hashes. The earlier DAS-042 results remain historical validation evidence.
See the [dashboard guide](LOGISTICS_DASHBOARD.md) for the local paths.

## Run when evidence and data are available

~~~powershell
$env:PYTHONPATH = 'src;.'
.\.venv\Scripts\python.exe -m dastak.evaluate_independent --input E:/secure/new_orders.parquet --provenance E:/secure/provenance.json --output E:/secure/independent_report.json
~~~

The evaluator refuses existing output, overlapping Olist IDs, approvals before
2018-10-01, missing provenance, invalid label maturity and unexpected columns.
It verifies the saved model and feature source hashes and compares the fixed
geography candidate, frozen time-only v1 and training prior. It never fits or
selects a model on the supplied data. Reports contain aggregate metrics and
input hashes. Keep source data and reports in an appropriately protected location.

The date and ID checks cannot detect all prior exposure or prove as-of
availability. Independently verify the provenance and source snapshots before
calling the result confirmatory. Review known-outcome coverage, average
precision, Brier score, conditional precision/recall and known late selections
per daily review slot. A small or censored cohort can produce unstable results.
Do not tune on this cohort and then reuse it as a fresh holdout.

## Placement questions

1. Why does an inspected holdout lose its value as independent confirmation?
2. How could a seller assignment recorded after approval leak future information?
3. Why do unknown outcomes affect review-queue metrics and calibration?
