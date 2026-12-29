# Current roadmap

## Completed research and application work

- [x] Build PostgreSQL order-level data and quality checks.
- [x] Define approval-time features, chronological splits and mature-label policies.
- [x] Train and compare baseline and logistics candidates using validation queues.
- [x] Analyze feature contributions and calibration limitations.
- [x] Build one Streamlit workspace for manual and CSV scoring, model selection, daily review queues and export.
- [x] Integrate the supplied logo in the header and browser tab.

- [x] Package the local demo with Docker Compose.

- [x] Deploy and verify the [public Render service](https://dastak-order-review.onrender.com) with a synthetic order.
- [x] Document the [demo and validation findings](REPORT/README.md).
- [x] Audit [feature availability](INDEPENDENT_EVALUATION.md) and prepare an independent evaluation path.
- [x] Add in-app guidance, a built-in sample and a compact queue locally.

## Future research

- [ ] Verify seller assignment, product attributes and promise revisions with timestamped source records.
- [ ] Obtain an independent evaluation period and measure ranking, calibration and unknown-outcome coverage.
- [ ] Decide whether calibration and a separately versioned model are justified.
- [ ] Add persistent review history and operational monitoring if the demo requires them.

The hosted demo uses a fixed research model. Production integration and automated retraining remain outside the current scope. Historical milestone details are in the development log.
