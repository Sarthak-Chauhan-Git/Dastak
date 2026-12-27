# Validation calibration and error analysis

## Method

Fit the fixed logistic pipeline and constant prior on the 60,442 valid mature training orders. Score all 13,844 April–May validation approvals. Compute probability errors only for the 11,180 valid deliveries observed before 2018-06-01. Select up to 20 reviews per day across all approvals before slicing. No calibration model was fitted and no test outcomes were queried.

## Findings

Logistic's mean predicted risk on known outcomes was 6.27%, compared with a 2.49% observed late rate. The constant prior predicted 5.97%. Logistic Brier score was 0.02575 and the constant score was 0.02546. Both overpredicted on this selected population. A Brier score combines several aspects of probability quality and is influenced by the low event rate.

At a 0.5 threshold, logistic found zero known late orders and missed all 278. Daily ranking found 40 known late orders in 1,160 reviews. A fixed threshold and a capacity-based queue answer different questions.

April had 238 known late orders among 6,549 known outcomes, with 96.62% outcome coverage. May had 40 among 4,631, with 65.54% coverage. The queue selected 29 and 11 known late orders respectively. The differing coverage makes the monthly rates difficult to compare. In the 22+ promised-lead-day slice, 7 of 132 known late orders were selected. In the 8–14 day slice, 11 of 41 were selected. The 0–7 day slice contains only three known late orders, so its 100% recall is unstable.

The largest logistic probability bin contains 10,118 known outcomes with mean risk 6.24% and late rate 2.61%. Higher-risk bins are sparse. See [the visual report](experiments/calibration_026/index.html), [bin counts](experiments/calibration_026/probability_bins.csv) and [error slices](experiments/calibration_026/error_slices.csv).

## Interpretation

Keep logistic as a provisional ranking candidate. Its probabilities should not be presented as reliable estimates for all approvals. Missing outcomes and cutoff-based selection can bias the apparent calibration. A calibrator fitted and assessed on the same validation outcomes would give an optimistic assessment. Consider a separate chronological calibration window if reliable probabilities become essential. The available validation period has already been used for selection.

## Reproduce

```powershell
$env:PYTHONPATH = 'src'
.\.venv\Scripts\python.exe -m dastak.calibration_analysis
```

The default writes to a new timestamped directory under `artifacts/calibration/`. Use `--output-dir` to choose a new directory. The recorded report includes the run metadata and aggregate tables.
