
# RailGrowth AI — Development Roadmap

## Project Vision

Develop a reliable, explainable analytical platform that helps railway engineers understand defect progression in rails and welds using historical USFD inspection records.

The project is being developed in measurable stages, with engineering validation and railway safety requirements treated as essential constraints.

## Phase 1 — Core Analytical Foundation

Status: Complete.

- [x] Establish project structure.
- [x] Define USFD inspection data schema.
- [x] Implement CSV data ingestion.
- [x] Implement structured record validation.
- [x] Develop inspection data preprocessing.
- [x] Implement physical location matching.
- [x] Calculate observed defect growth rates.
- [x] Estimate statistical growth uncertainty.
- [x] Develop transparent maintenance priority screening.
- [x] Add score explainability.
- [x] Implement unit tests for core analytical modules.
- [x] Validate input handling and missing-data behaviour.

## Phase 2 — Integrated Analysis Pipeline

Status: Complete.

- [x] Build a single interface connecting analytical modules.
- [x] Process inspection records through the analysis pipeline.
- [x] Generate location-wise defect histories.
- [x] Integrate growth and uncertainty analysis.
- [x] Integrate maintenance priority screening.
- [x] Produce structured analytical output.
- [x] Add end-to-end integration tests.
- [x] Validate pipeline output contracts.
- [x] Add traffic exposure analysis.
- [x] Integrate traffic-normalised descriptive growth analysis.
- [x] Test intermediate cumulative traffic decreases.
- [x] Verify preservation of source measurements and missing values.

## Phase 3 — Predictive Modelling

Status: In progress.

### Implemented

- [x] Develop a linear regression forecasting baseline.
- [x] Generate future defect-size estimates.
- [x] Calculate statistical prediction intervals.
- [x] Implement forecast input validation.
- [x] Develop forecast evaluation metrics.
- [x] Calculate MAE, RMSE and MAPE.
- [x] Handle zero actual measurements in MAPE calculations.
- [x] Implement rolling-origin historical backtesting.
- [x] Use expanding training windows.
- [x] Generate overall backtest performance reports.
- [x] Generate per-location performance reports.
- [x] Integrate forecasting and backtesting into the analysis pipeline.
- [x] Validate forecast output and historical evaluation behaviour.
- [x] Reject invalid and non-finite defect-size measurements.

### Remaining research and development

- [ ] Investigate nonlinear defect progression models.
- [ ] Develop defect-category-specific forecasting.
- [ ] Investigate maintenance intervention covariates.
- [ ] Investigate traffic and axle-load covariates in predictive models.
- [ ] Research remaining-service-life estimation.
- [ ] Improve prediction interval calibration.
- [ ] Evaluate forecast performance on representative authorised railway records.
- [ ] Conduct independent external validation.

Predictive models will only be considered operationally meaningful after validation against representative historical railway data and subsequent inspection outcomes.

## Phase 4 — Engineering Decision Support

Status: Planned.

- [ ] Develop engineering review dashboards.
- [ ] Display historical defect progression.
- [ ] Visualise growth uncertainty and prediction intervals.
- [ ] Identify locations requiring further assessment.
- [ ] Support configurable engineering screening criteria.
- [ ] Generate inspection and maintenance review reports.
- [ ] Maintain traceability of analytical results.
- [ ] Present data-quality and confidence limitations clearly.

## Phase 5 — API and Web Platform

Status: Planned.

- [ ] Develop a documented analytical API.
- [ ] Build a responsive mobile-friendly web interface.
- [ ] Support structured inspection data uploads.
- [ ] Display location-wise analytical results.
- [ ] Visualise historical and predicted defect trends.
- [ ] Provide downloadable reports.
- [ ] Introduce role-based access controls.
- [ ] Implement secure data handling.

## Phase 6 — Validation and Railway Integration

Status: Planned.

- [ ] Obtain authorised historical USFD datasets.
- [ ] Validate location-matching performance.
- [ ] Assess measurement repeatability and inspection variability.
- [ ] Evaluate prediction accuracy against subsequent inspections.
- [ ] Assess performance across different defect categories.
- [ ] Calibrate uncertainty estimates.
- [ ] Conduct independent engineering review.
- [ ] Investigate integration with railway asset records.
- [ ] Review cybersecurity and deployment requirements.
- [ ] Obtain necessary operational approvals.

## Phase 7 — Submission and Demonstration

Status: Planned.

- [ ] Complete technical documentation.
- [ ] Prepare reproducible demonstration datasets.
- [ ] Document automated test results.
- [ ] Document backtesting and evaluation results.
- [ ] Prepare solution architecture diagrams.
- [ ] Prepare technical proposal.
- [ ] Document innovation and engineering value.
- [ ] Develop a demonstration presentation.
- [ ] Prepare the Indian Railways RailTech submission package.

## Development Principles

1. Engineering evidence must take priority over impressive-looking predictions.
2. Missing measurements must remain distinguishable from zero.
3. Every analytical result should be traceable.
4. Synthetic data must be clearly labelled.
5. Historical backtesting must not be confused with independent external validation.
6. Predictive models must be independently evaluated before operational use.
7. Traffic-normalised descriptive ratios must not be presented as causal models.
8. Railway safety procedures must never be overridden by software outputs.
9. Operational deployment requires appropriate railway authorisation and engineering acceptance.
