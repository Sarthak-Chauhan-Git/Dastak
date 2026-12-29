# Dastak â€” Late delivery review at payment approval

[Presentation PDF](Dastak.pdf) Â· [Feature chart](feature_comparison.png) Â· [Synthetic demo orders](demo_orders.csv)

## Three-minute walkthrough

1. Open the [hosted demo](https://dastak-order-review.onrender.com) or start the [local Docker image](../RENDER.md). Use a fresh session with **Time + geography** selected.
2. Open **Order assessment â†’ CSV upload**. Choose **Try 24 sample orders** in the updated app, or upload demo_orders.csv and select **Assess CSV**. The 24 fictional orders share one approval day. All have mapped ZIPs.
3. Open **Review queue**. Set daily capacity to 20 and rows per page to 20. DEMO-19 ranks first at about 38.1%. All 24 diagnostic classes read On time. The queue still identifies 20 orders for review.
4. Turn on **Within review budget only**. The four orders outside the budget disappear. Lower capacity to five and check that the first five retain their ranks. Mark an order reviewed and export the filtered queue.
5. Open **Model insights**. Explain that the figures come from historical validation. The synthetic orders have no outcomes and contribute no performance metrics.

## How the system works

The [Olist data](../LOGISTICS_DATASET.md) feeds PostgreSQL. The order key joins orders to items. Each item links to a seller and product. Customer and seller ZIP prefixes link to median coordinates. Grouping items before joining totals to orders prevents a multi-item order from appearing multiple times in training.

~~~mermaid
flowchart LR
    A[Orders and items] --> B[PostgreSQL order features]
    B --> C[Chronological split]
    C --> D[Fit preprocessing and logistic regression]
    D --> E[Saved pipeline]
    F[Form or CSV] --> G[Aggregate by order]
    G --> E
    E --> H[Score and rank by day]
    H --> I[Review and export]
~~~

A delivery is late when its calendar date exceeds the promised date. Training used 60,442 approvals with mature labels before April 1, 2018. Validation retained all April and May approvals. Labels had to be available before June 1. Actual delivery timestamps stay outside the predictors.

The [pipeline](../TRAINING_PIPELINE.md) learns clipping limits, medians, encoding and scaling from training data. The geography model uses approval lag, cyclic hour and weekday, promised lead days, customer state, mean and maximum distance, mapping coverage and cross-state fraction. It scores locally. The queue breaks ties by order reference and keeps review decisions in the session.

## Results and interpretation

The DAS-061 feature comparison used a common validation queue and 20 daily slots. Time alone found 40 known late orders. Adding customer state raised this to 82. Time plus geography found 93. Adding order and product features yielded 84. The [chart](feature_comparison.png) uses the saved DAS-061 diagnostics.

| Measure | Result | Interpretation |
|---|---:|---|
| Conditional recall | 33.45% | 93 of 278 known late orders selected |
| Conditional precision | 11.92% | 93 of 780 reviewed orders with known outcomes |
| Observed yield | 8.02% | 93 known late selections across all 1,160 slots |
| Average precision | 0.09271 | Ranking performance on known outcomes |
| Brier score | 0.02495 | Mean squared probability error on known outcomes |

Of 13,844 approvals, 2,664 had unknown outcomes. Those orders occupied 380 review slots. Missing labels can bias the comparison. The model missed 185 known late orders. Mean predicted risk among known outcomes was 6.22% and observed lateness was 2.49%. Use the scores for prioritization.

The [availability audit](../INDEPENDENT_EVALUATION.md) explains why independent evaluation requires fresh data. Seller assignment and address history remain unverified at approval. A customer-state-only model is an alternative when seller location is unavailable. Historical outcomes cannot establish whether manual review prevents delays.

## Interview practice

1. Why could all 24 demo orders have the same class while only 20 qualify for review?
2. Why does the denominator change from 780 for precision to 1,160 for observed yield?
3. How could a seller assignment updated after approval introduce leakage?

Try explaining the second question using the 380 unknown outcomes before looking at the table.
