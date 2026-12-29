# Current roadmap

## Completed research and application work

- [x] Build PostgreSQL order-level data and quality checks.
- [x] Define approval-time features, chronological splits and mature-label policies.
- [x] Train and compare baseline and logistics candidates using validation queues.
- [x] Analyze feature contributions and calibration limitations.
- [x] Build one Streamlit workspace for manual and CSV scoring, model selection, daily review queues and export.
- [x] Integrate the supplied logo in the header and browser tab.

- [x] Package the local demo with Docker Compose.

## Next milestones

- [ ] Verify the public Render service using the synthetic demo.

- [x] Audit available source evidence and document unresolved timing assumptions. See [the audit](INDEPENDENT_EVALUATION.md).
- [ ] Verify seller assignment, product attributes and promise revisions with timestamped source records.
- [x] Prepare a guarded independent evaluation path.
- [ ] Obtain an independent evaluation period and measure ranking, calibration and unknown-outcome coverage.
- [ ] Decide whether calibration and a separately versioned model are justified.
- [ ] Add persistent review history and operational monitoring if the demo requires them.
- [x] Document a reproducible demo and validation findings in the [report](REPORT/README.md).

A production service, cloud deployment and automated retraining remain outside the current scope. Historical milestone details are in the development log.
