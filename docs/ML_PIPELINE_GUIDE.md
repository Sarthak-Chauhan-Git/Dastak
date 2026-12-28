> Historical guide to the time-only baseline. For the current unified logistics workspace, see [architecture](ARCHITECTURE.md), [training](TRAINING_PIPELINE.md) and [dashboard](LOGISTICS_DASHBOARD.md).

# Dastak ML pipeline — learning guide

This guide follows the implementation from the original CSV files to a new order's risk score. It also explains why we made each decision and gives practice questions after every topic. Start at the beginning on your first read. The questions are useful for placement interviews as well.

Dastak is a simulated decision-support project. It ranks approved orders for a limited manual-review queue. It has no validated production logistics service, and a high score does not prove an order will be late.

### System overview

~~~mermaid
flowchart TD
    A[Local Olist CSVs] --> B[Validate and load]
    B --> C[(PostgreSQL orders and order_items)]
    C --> D[SQL label view and chronological queries]
    D --> E[Pandas training and validation data]
    E --> F[Fit and compare sklearn pipelines]
    F --> G[Freeze selected pipeline and manifest]
    G --> H[Evaluate once on held-out orders]
    G --> I[Load trusted pipeline for new inputs]
    J[New approval-time inputs] --> I
    I --> K[Risk scores]
    K --> L[Daily review ranking]
~~~

Training uses historical outcomes. Prediction uses approval-time inputs and the saved pipeline. The diagram's daily queue is a simulation of the review policy.

## 1. The problem and the prediction moment

At the moment an order is approved, we want to estimate its relative risk of arriving after its promised delivery date. The operations team can then decide which orders to investigate first.

The unit of prediction is **one approved order**. An order can contain several items, but we produce one score for the order. The actual delivery date becomes available later and is used to evaluate historical predictions.

The target is defined using calendar dates as stored in the source. A delivered order is late when its actual delivery date is after its promised date. An order delivered on the promised date is on time. Canceled, unresolved or missing-outcome orders have no binary label.

| Promise | Actual delivery | Label |
|---|---|---|
| 10 June | 8 June | 0, on time |
| 10 June | 10 June | 0, on time |
| 10 June | 13 June | 1, late |
| 10 June | Unknown | NULL, unknown |

A delivery before approval is invalid for the final training and evaluation policy. Source timestamps have no timezone offsets, so we preserve their stored calendar dates. A real service needs a verified timezone policy.

### Questions to practice

1. When exactly does Dastak make a prediction?
2. Why is an unknown outcome different from an on-time outcome?
3. Why would using actual delivery date as a predictor make the model misleading?

## 2. Source files and ingestion

The source is the Olist Brazilian E-Commerce dataset. Our loader uses these two local files

- `olist_orders_dataset.csv` for order identifiers, status and timestamps.
- `olist_order_items_dataset.csv` for the individual items, sellers, prices and freight.

The files are loaded into PostgreSQL through `src/dastak/data/load_orders.py`. The loader checks required headers and values, parses timestamps, validates item numbers and monetary amounts, and uses Psycopg's PostgreSQL COPY interface. Both files are appended in one transaction. A failure rolls back the transaction. Existing keys are not replaced.

The loader's default mode only validates files. The `--load` option writes to the configured database. The data is already loaded locally, so do not run the load command again against the same tables. Duplicate keys should fail. Keep raw files and connection credentials outside Git.

An ingestion step is useful when data arrives. Model training can then query the database repeatedly without importing the CSVs each time.

### Questions to practice

1. What is the difference between ingestion and fetching training data?
2. Why load both files in a transaction?
3. What should happen if the same order ID is loaded twice?

## 3. PostgreSQL tables and relationships

The schema is in [01_schema.sql](../sql/01_schema.sql). It creates two physical tables in the `dastak` schema.

| Table | Key | Important columns |
|---|---|---|
| `orders` | Primary key `order_id` | `customer_id`, status, purchase, approval, actual and estimated delivery timestamps |
| `order_items` | Composite primary key `(order_id, order_item_id)` | `product_id`, `seller_id`, price, freight and shipping limit date |

`order_items.order_id` is a foreign key referencing `orders.order_id`. A single order can have zero or more recorded item rows. The composite key allows item number 1 to occur in different orders while preventing the same item number from being repeated within one order.

### Entity relationship diagram

The diagram shows the actual stored tables. Customer, product and seller IDs are retained as columns. Their own dimension tables and foreign keys are not part of this schema.

~~~mermaid
erDiagram
    ORDERS ||--o{ ORDER_ITEMS : contains
    ORDERS {
        text order_id PK
        text customer_id
        text order_status
        timestamp order_purchase_timestamp
        timestamp order_approved_at
        timestamp order_delivered_carrier_date
        timestamp order_delivered_customer_date
        timestamp order_estimated_delivery_date
    }
    ORDER_ITEMS {
        text order_id PK, FK
        int order_item_id PK
        text product_id
        text seller_id
        timestamp shipping_limit_date
        numeric price
        numeric freight_value
    }
~~~

The relationship is one-to-many. The `PK, FK` marking means the order ID is both part of the item primary key and a foreign key. The item ID completes that primary key.

### Why we aggregate before joining

Imagine order A has three items priced at 100, 200 and 150. A direct join to items produces three rows for A. If we trained on that join, A would appear three times and could receive disproportionate weight.

[03_order_rollup.sql](../sql/03_order_rollup.sql) first groups items by order ID, then left-joins the totals to orders. The result for A has item count 3 and total price 450. A left join preserves orders with no recorded items. Their count and totals are set to zero by convention, so check the count before interpreting a zero total.

The rollup is available for analysis. The frozen model does not use item or geography features because their approval-time availability was not sufficiently established.

### Views used by the pipeline

A view is a saved SQL query. It presents a table-like result without storing a separate copy of these rows.

- `dastak.order_rollup` returns one row per order with item count, total price and freight.
- `dastak.order_labels` returns one row per order with `late` equal to 0, 1 or NULL.
- `dastak.order_cohorts`, defined in [06_cohorts.sql](../sql/06_cohorts.sql), assigns chronological cohorts and exposes development labels using the cutoff rules.

These views join to orders by order ID. They are not additional physical tables in the ER diagram. The Python extraction code also contains explicit queries that enforce the final validity rules.

### Questions to practice

1. What is a primary key, and what is a foreign key in our schema?
2. Why is the item key made of two columns?
3. What happens if we join orders directly to all items before training?
4. Why use a left join for the rollup?

## 4. SQL labels and fetching data

[04_label.sql](../sql/04_label.sql) creates the label view. Its logic checks the delivered status and the presence of actual and promised dates, then compares their calendar dates. Everything else stays NULL.

The final training query in [cohorts.py](../src/dastak/data/cohorts.py) joins orders to that view. It also requires the actual delivery timestamp to be at or after approval and strictly before 1 April 2018. This excludes invalid or not-yet-observed training labels.

A simplified version of the final query is shown below.

~~~sql
SELECT
    o.order_id,
    o.order_approved_at,
    o.order_purchase_timestamp,
    o.order_estimated_delivery_date,
    l.late
FROM dastak.orders AS o
JOIN dastak.order_labels AS l USING (order_id)
WHERE o.order_approved_at < timestamp '2018-04-01'
  AND l.late IS NOT NULL
  AND o.order_delivered_customer_date >= o.order_approved_at
  AND o.order_delivered_customer_date < timestamp '2018-04-01'
ORDER BY o.order_approved_at, o.order_id;
~~~

Notice that actual delivery time appears in the filter and label view. It never enters the model input columns. The order ID identifies rows and breaks ranking ties. It is also excluded from predictors.

The fetch function opens a local database connection using the configured environment variable or local .env file. It starts a read-only transaction, sets a statement timeout, executes the query with Psycopg and constructs a Pandas DataFrame from the returned rows and column names. No credentials belong in the guide or in Git.

The relevant call chain for the final fit is

~~~text
freeze_model.main()
    → fetch_training_orders()
    → _fetch_local_readonly(TRAINING_QUERY)
    → Psycopg cursor.execute() and cursor.fetchall()
    → pandas.DataFrame
    → save_frozen_model()
~~~

The query returns the order ID, three input timestamps and the historical label. The fitting function explicitly selects the three input columns and passes the label separately as y.

The main extraction functions serve different purposes

- `fetch_training_orders()` returns only the valid mature training rows for the frozen fit.
- `fetch_full_queue_development()` returns training rows and every validation approval, with unknown validation labels preserved.
- `fetch_final_holdout()` is called by the held-out evaluator after it verifies the frozen artifact.

A DataFrame is an in-memory table. The historical labels are in the fetched training data. For a new prediction, only the three input columns are needed.

### Questions to practice

1. Why do we join the label view using order ID?
2. Why can actual delivery time be used in SQL while remaining forbidden as a predictor?
3. What is the role of Psycopg, and what is the role of Pandas?

## 5. Chronological splitting and label maturity

We split by approval time to simulate learning from the past and predicting later orders. The reason is the direction of time in real deployment. A random split could expose the model to future patterns when evaluating earlier orders.

| Cohort | Approval period | Approvals | Label policy |
|---|---|---:|---|
| Train | Before 1 April 2018 | 66,476 | Valid delivery observed before 1 April |
| Validation | 1 April to before 1 June 2018 | 13,844 | Valid delivery observed before 1 June |
| Holdout | 1 June to before 1 October 2018 | 18,961 | Valid delivery observed before 1 October |

The final model trained on 60,442 valid mature orders. The difference from all training approvals comes from unknown, late-observed and invalid outcomes. The 1 October cutoff was fixed before the final holdout evaluation. The source snapshot time is unverified, so delivery time is a proxy for when a label became available.

Fixed validity checks can be applied when extracting each cohort. Learn statistical imputation or outlier limits from the training period only. Apply the same learned rules to later periods.

### Why split before fitting preprocessing?

Suppose training values are 2, 4 and 6, while a future value is 100. If we calculate the mean from all four values, the training process learns something about the future. We fit the imputer and scaler on training data and reuse their parameters on later orders.

### What about missing values and outliers before splitting?

We can inspect schema validity and define fixed data-quality rules. Statistical choices such as medians, clipping limits and scaling parameters must be learned from training data. We avoid selecting those rules from validation or test distributions. An unusual value is not automatically an error.

### What happens if an old order is delivered later?

An order approved on 30 March and delivered on 5 April belongs to the training approval period, but its label was unavailable on 1 April. It is excluded from the final training fit. This avoids using an outcome that was still in the future at the training cutoff.

This filtering creates a limitation. Fast deliveries are more likely to have labels by the cutoff. We measured coverage and ran a 30-day sensitivity experiment, but equal follow-up alone does not recover every unknown outcome. The model may learn from a selected population.

### Questions to practice

1. Why is a chronological split useful even when all columns are numeric?
2. A March order is delivered in April. Can its label be used on 1 April?
3. Why does fitting a scaler on the whole dataset cause leakage?
4. How can a maturity cutoff introduce selection bias?

## 6. Exploratory data analysis and feature selection

EDA helps us understand the data before choosing a model. The reports are under [docs/EDA](EDA/). We examined missingness, duplicate identifiers, label balance, timestamp patterns and outcome coverage. The label-maturity and fixed-follow-up reports show how cutoff rules change the evaluated population.

Late orders are relatively uncommon. In the final training cohort, about 5.97% were late. A classifier that always predicts on time would have about 94% accuracy on that cohort while finding no late orders. That is why accuracy alone is a poor measure for this task.

We also audited candidate features. Item totals and geographic information could be useful, but the extract does not establish their exact availability at approval. They remain outside the frozen model. The promised date is assumed to be the original promise communicated at purchase. That assumption is unverified because revision history is unavailable.

### Questions to practice

1. Why can 94% accuracy be useless for identifying late orders?
2. Why did we exclude item totals from the final model?
3. What evidence would you want before using seller history as a feature?

### Does class imbalance mean the model is overfitting?

Class imbalance makes rare cases harder to learn. A complex model may fit noise, but imbalance alone does not prove overfitting. Compare training and later validation performance to investigate it.

### Why keep local PostgreSQL?

PostgreSQL already supplies the structured data and SQL queries this pipeline needs. A hosted service such as Supabase could be considered for deployment. Changing hosting would require reviewing access, costs and data handling. The current training design works with the local database.

## 7. Feature engineering

[engineering.py](../src/dastak/features/engineering.py) converts three input columns into six numeric features.

| Input or calculation | Engineered feature |
|---|---|
| Approval time minus purchase time, in hours | `approval_lag_hours` |
| Sine of the approval hour on a 24-hour cycle | `approval_hour_sin` |
| Cosine of the approval hour on a 24-hour cycle | `approval_hour_cos` |
| Sine of the approval weekday on a 7-day cycle | `approval_weekday_sin` |
| Cosine of the approval weekday on a 7-day cycle | `approval_weekday_cos` |
| Promised calendar date minus approval calendar date | `promised_lead_days` |

For example, a purchase at 10:00 and approval at 12:30 give a lag of 2.5 hours. Approval on 1 June with a promise for 9 June gives 8 promised lead days.

### Why sine and cosine?

The hours 23 and 0 are one hour apart on a clock. Their plain numeric difference is 23. We map an hour h to an angle using 2πh/24 and then use its sine and cosine. The resulting pair places nearby hours near each other on a circle. Weekdays use the same idea with seven positions.

Both components are needed to distinguish positions around the circle. Their numerical distance is a distance in the encoded circle, not literally a number of hours.

The feature builder rejects missing approval times, timezone-aware timestamps and negative approval lag. Missing purchase or promise values can produce missing numeric features for the fitted imputer.

### Questions to practice

1. How would you calculate approval lag from two timestamps?
2. Why do we use sine and cosine for 23:00 and 00:00?
3. What information would leak if actual transit duration were included?

## 8. Preprocessing and the sklearn pipeline

[preprocessing.py](../src/dastak/features/preprocessing.py) builds the numeric preprocessing steps. A median imputer fills missing values using training medians. It can add missingness indicators for columns that had missing values during fitting. A StandardScaler then uses training means and standard deviations.

The scaling formula is

~~~text
scaled value = (value - training mean) / training standard deviation
~~~

The imputer and scaler are fitted on training data. Validation, holdout and new orders use those same fitted values. A new order never triggers a new fit.

[baseline.py](../src/dastak/models/baseline.py) constructs a scikit-learn Pipeline containing feature engineering, preprocessing and the classifier. Keeping the steps together makes it harder to accidentally apply different transformations during training and prediction.

~~~python
pipeline.fit(X_train, y_train)
scores = pipeline.predict_proba(X_validation)[:, 1]
~~~

During `fit`, preprocessing learns its parameters and the classifier learns from the transformed training features and labels. During `predict_proba`, the pipeline transforms inputs using the already fitted steps and then scores them.

### Questions to practice

1. What is the difference between `fit` and `transform`?
2. If training data is scaled, should validation and test use their own means?
3. Why keep preprocessing and the classifier in one pipeline?

## 9. Training and comparing models

The initial training script is [train.py](../src/dastak/train.py). The broader comparison is in [benchmark.py](../src/dastak/benchmark.py), and [full_queue_benchmark.py](../src/dastak/full_queue_benchmark.py) evaluates all validation approvals. Earlier experiments used narrower labelled cohorts. The final comparison used the valid training cohort and the full validation queue.

We compared five fixed-parameter candidates.

| Candidate | How it works |
|---|---|
| Constant prior | Gives every order the training late rate. It provides a transparent reference. |
| Logistic regression | Learns a weighted combination of features and applies a sigmoid. |
| Decision tree | Splits data into groups using feature rules. |
| Random forest | Combines predictions from many trees. Our benchmark used 200 trees. |
| Histogram gradient boosting | Adds trees sequentially to improve the training loss. |

### How logistic regression scores an order

The model computes a weighted sum of transformed features and an intercept.

~~~text
z = intercept + w1*x1 + w2*x2 + ... + w6*x6
score = 1 / (1 + exp(-z))
~~~

The sigmoid maps the result to a value between 0 and 1. The coefficients are learned during training. They describe associations within this fitted model. A positive coefficient raises log-odds as the standardized feature increases with the other transformed inputs held fixed. The sine and cosine terms describe time jointly.

The frozen model's standardized approval-lag coefficient was about +0.1501 and promised-lead coefficient about -0.0840. These values do not establish causation.

### Why logistic regression was selected

On the full validation queue, logistic regression selected 40 known late orders in 1,160 review slots. Random forest selected 33, histogram gradient boosting 32, decision tree 30 and the constant baseline 25. Logistic led the fixed candidates on observed yield. This result applies to this experiment and feature set. A more complex model could win with different data or tuning.

The final model uses the default unweighted logistic loss with `max_iter=1000` and seed 42. No oversampling or class weighting was used for the frozen fit.

### Questions to practice

1. What does the sigmoid do?
2. Why might a random forest perform worse than logistic regression here?
3. What does a positive standardized coefficient mean?
4. Why do we compare against a constant prior?

### Why not use a lazy classifier library?

We compared a small set of scikit-learn estimators explicitly. This makes the chronological split, training-only preprocessing, daily capacity and unknown-label handling visible. A comparison library could automate some fits, but we would still need to enforce those evaluation rules.

## 10. Thresholds, ranking and manual review

Dastak scores every approved order. The simulated team can manually review up to **20 orders per day**. That number is a business assumption used in the experiment. It is not a requirement of machine learning. A real team would choose capacity based on staff time, review cost and the value of intervention.

Daily ranking sorts orders by descending risk, with order ID breaking ties. If fewer than 20 arrive, all can be selected. The experiment assumes an end-of-day batch, when all orders for that day are available. A live system that reviews orders immediately needs a different queue policy.

Why not select the top 60 across three days? That could allocate 50 reviews to Monday even if the team can handle only 20 that day. It could also use knowledge of Tuesday's orders before they arrive. Daily ranking respects the assumed daily budget.

Why not review all orders? A company with enough capacity could. Our experiment tests how well the model prioritizes scarce review slots. Human review consumes resources, and the historical study does not show that reviewing an order would prevent a delay.

### Why can a 0.5 threshold find zero late orders?

Suppose four orders have scores 0.18, 0.12, 0.06 and 0.03. The first two turn out late. At threshold 0.5, none is classified as late, so recall is zero. A queue with two slots selects the first two. The ranking can be useful even when the scores are all below 0.5.

In our held-out evaluation, the 0.5 threshold found zero known late orders. Daily ranking found 90. The threshold is a diagnostic and was not tuned on the holdout.

Unknown outcomes still consume review slots. Removing them before ranking would use future knowledge that the team does not have when choosing the queue.

### Questions to practice

1. Why do we score all orders while reviewing only 20 per day?
2. Why is the capacity daily instead of a single total over the test period?
3. If all scores are below 0.5, can the highest-ranked orders still be useful?
4. What would need to change for a team that reviews orders immediately?

## 11. Evaluation metrics and calibration

We use several metrics because each answers a different question. For binary predictions, TP is a correctly predicted late order, FP is an on-time order predicted late, and FN is a late order predicted on time.

~~~text
Precision = TP / (TP + FP)
Recall    = TP / (TP + FN)
F1        = 2*TP / (2*TP + FP + FN)
~~~

For the review queue, a positive selection means the order was selected for review. Conditional precision divides known late selections by selected orders with known labels. Conditional recall divides known late selections by all known late orders. Observed yield divides known late selections by every review slot used, including slots with unknown outcomes.

Average precision summarizes ranking quality across score thresholds. It is sensitive to the positive-class rate. The Brier score averages squared differences between scores and binary outcomes over known labels. Lower is better, although a low event rate can make a constant predictor look strong.

Calibration asks whether a score of, for example, 10% corresponds to about 10 late outcomes per 100 comparable orders. In validation, logistic averaged 6.27% on known outcomes while the observed late rate was 2.49%. We retained the scores for ranking and did not fit a calibrator. Fitting and assessing calibration on the same validation outcomes would be optimistic. A separate chronological calibration period would be needed for a stronger assessment.

We also examined errors by approval month, weekday, promised lead range and score bin. Small slices and different outcome coverage make comparisons uncertain. We selected reviews across the full queue before calculating slices.

### Questions to practice

1. What is the difference between precision and recall?
2. Why can the constant baseline have a good Brier score?
3. What does calibration mean, and why did we defer fitting a calibrator?
4. Why is observed yield different from conditional precision?

## 12. Freezing and evaluating the final model

[freeze_model.py](../src/dastak/freeze_model.py) fetches training data and calls the fitting and saving code in [frozen.py](../src/dastak/models/frozen.py). The chosen model is `dastak-logistic-v1`. We retained the training-only fit so the final evaluation uses the same policy compared on validation. Refitting on training plus validation would produce a different model.

The local artifact directory contains

~~~text
artifacts/models/dastak_logistic_v1/
    pipeline.joblib
    manifest.json
~~~

The joblib file contains the fitted pipeline. The manifest records the model version, policy, training count and fingerprint, library versions, and hashes of the model and relevant source files. The loader checks these before loading. Hashes detect changes and do not make untrusted joblib files safe. Load only artifacts you trust. Both files are local and ignored by Git.

[evaluate_holdout.py](../src/dastak/evaluate_holdout.py) verifies the frozen model, fetches the holdout and evaluates it without fitting. The report directory must be new. The holdout was opened once for the recorded final evaluation. Do not use it for tuning or repeatedly run evaluation to choose a model.

### Final held-out result

| Metric | Logistic | Constant prior |
|---|---:|---:|
| Approved orders | 18,961 | 18,961 |
| Known outcomes | 18,609 | 18,609 |
| Known late orders | 669 | 669 |
| Review slots | 1,725 | 1,725 |
| Known late selected | 90 | 35 |
| Conditional recall | 13.45% | 5.23% |
| Conditional precision | 5.43% | 2.07% |
| Observed yield | 5.22% | 2.03% |
| Average precision | 0.06202 | 0.03595 |
| Brier score | 0.03511 | 0.03522 |

Logistic selected 90 known late orders compared with 35 for the constant baseline, about 2.57 times as many. It still missed 579 of the 669 known late orders. Of its 1,725 selections, 68 had unknown outcomes. The mean score on known outcomes was 6.23% against a 3.60% observed late rate. The results support a provisional ranking use, with limited calibration and uncertain real-world impact.

See the [model card](MODEL_CARD.md), [frozen policy](FROZEN_MODEL_POLICY.md) and [tabular holdout report](experiments/holdout_028/index.html).

### Questions to practice

1. Why freeze the model before looking at held-out outcomes?
2. Why did we keep the training-only fit?
3. What is recorded in the manifest, and what do its hashes check?
4. How do you calculate 13.45% conditional recall from the table?

## 13. Making a new prediction

A new order requires approval time, purchase time and promised delivery date. It does not need a final status, actual delivery date or label. The model can score a supplied DataFrame without a database connection. The unified workspace also accepts geography, order and product inputs for the logistics candidates.

From the project root, set the module path in PowerShell

~~~powershell
$env:PYTHONPATH = 'src'
~~~

Then use the project's .venv Python interpreter for this illustrative example. The score is computed when you run it.

~~~python
import pandas as pd
from dastak.models.frozen import load_frozen_model

model, manifest = load_frozen_model("artifacts/models/dastak_logistic_v1")
order = pd.DataFrame([{
    "order_approved_at": "2026-12-26 12:00:00",
    "order_purchase_timestamp": "2026-12-26 10:30:00",
    "order_estimated_delivery_date": "2027-01-03",
}])

score = model.predict_proba(order)[0, 1]
print(score)
~~~

The pipeline calculates 1.5 approval-lag hours, the cyclical time features and 8 promised lead days. It applies the saved imputer and scaler, then logistic regression returns scores for classes 0 and 1. `[0, 1]` selects the late-class score for the first row.

For a batch, score every row and attach its order ID and approval timestamp. [queue.py](../src/dastak/evaluation/queue.py) selects the highest scores up to daily capacity. It needs `order_id`, `order_approved_at` and `risk_score`. The model score is useful for ordering, but its percentage is not a reliably calibrated probability for all approvals.

### Questions to practice

1. Does a new prediction call `fit` or `predict_proba`?
2. Does inference need the actual delivery date?
3. Why does the saved model require the same feature code and compatible environment?
4. Can we score 1,000 orders and review only 20?

## 14. Which file runs what?

There are two levels of orchestration. The scikit-learn model pipeline is defined in `models/baseline.py`. It connects feature engineering, preprocessing and the classifier. The wider workflow uses separate commands so we can inspect results and approve decisions between stages.

| File under `src/dastak/` | Responsibility |
|---|---|
| `data/load_orders.py` | Validate and optionally load CSVs |
| `data/cohorts.py` | Fetch chronological cohorts from PostgreSQL |
| `features/engineering.py` | Build approval-time features |
| `features/preprocessing.py` | Configure imputation and scaling |
| `models/baseline.py` | Construct the sklearn pipeline |
| `train.py` | Train initial baselines |
| `benchmark.py` | Compare candidate classifiers |
| `sensitivity.py` | Compare follow-up policies |
| `full_queue_benchmark.py` | Compare models on the full validation queue |
| `calibration_analysis.py` | Analyze calibration and error slices |
| `evaluation/queue.py` | Select daily review slots |
| `evaluation/full_queue.py` | Calculate full-queue and conditional metrics |
| `models/frozen.py` | Save and verify the frozen pipeline |
| `freeze_model.py` | Run the training-only freeze |
| `evaluate_holdout.py` | Evaluate the verified frozen model |

There is no single command that automatically reruns ingestion, EDA, selection and final evaluation. For study, read the SQL and extraction code first, then feature engineering, preprocessing, model construction and evaluation. The reports and model card record the completed runs.

The freeze command refuses an existing artifact directory. The holdout command refuses an existing report directory. Preserve the recorded results. Any future model version needs a new evaluation design because this holdout has already been examined.

### Questions to practice

1. Which file constructs the sklearn pipeline?
2. Which file fetches the final training rows?
3. How is the overall workflow different from the sklearn Pipeline object?
4. What would you inspect first if prediction features differed from training features?

## 15. Final recap and interview exercise

The path is

~~~text
Local CSVs → validated PostgreSQL tables
    → SQL labels and time-safe cohorts
    → Pandas DataFrame
    → feature engineering
    → training-fitted imputation and scaling
    → logistic regression
    → saved, verified pipeline
    → new-order risk scores
    → daily review ranking
~~~

The historical training path includes labels and fitting. The new-order prediction path uses only approval-time inputs and the saved transformations.

Try explaining this scenario in your own words. An order is approved on Monday, promised for Friday and delivered the following Tuesday. At approval, which fields can the model use? When can the actual outcome become a label? How would the review queue choose between this order and another with a higher score?

For placement preparation, practice giving a one-minute answer about the pipeline, then a deeper answer about leakage, class imbalance and the difference between ranking and classification. The most important limitation is that historical ranking quality does not prove that intervention will prevent a late delivery.
