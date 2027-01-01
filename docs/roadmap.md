
# RailGrowth AI — Development Roadmap

## Project Vision

Develop a reliable, explainable analytical platform that helps railway engineers understand defect progression in rails and welds using historical USFD inspection records.

The project will progress through measurable development and validation stages.

## Phase 1 — Core Analytical Foundation

Status: In development.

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
- [ ] Complete automated test integration.
- [ ] Review consistency across analytical modules.

## Phase 2 — Integrated Analysis Pipeline

Planned.

- Build a single interface connecting all analytical modules.
- Process inspection records from ingestion to final results.
- Generate location-wise defect histories.
- Detect duplicate and potentially conflicting observations.
- Report insufficient or ambiguous location matches.
- Produce structured analytical output.
- Add end-to-end integration tests.

## Phase 3 — Predictive Modelling

Planned.

- Develop historical baseline forecasting.
- Investigate nonlinear defect progression.
- Incorporate traffic loading information.
- Incorporate maintenance interventions.
- Evaluate defect-category-specific behaviour.
- Investigate remaining-service-life estimation.
- Develop calibrated prediction intervals.
- Compare predictions with subsequent inspection records.

Predictive models will only be considered operationally meaningful after validation against representative historical railway data.

## Phase 4 — Engineering Decision Support

Planned.

- Develop engineering review dashboards.
- Display historical defect progression.
- Visualise measurement uncertainty.
- Identify locations requiring further assessment.
- Support configurable engineering screening criteria.
- Generate inspection and maintenance review reports.
- Maintain traceability of analytical results.

## Phase 5 — API and Web Platform

Planned.

- Develop a documented analytical API.
- Build a responsive mobile-friendly web interface.
- Support structured inspection data uploads.
- Display location-wise analytical results.
- Provide downloadable reports.
- Introduce role-based access controls.
- Implement secure data handling.

## Phase 6 — Validation and Railway Integration

Planned.

- Obtain authorised historical USFD datasets.
- Validate location-matching performance.
- Evaluate measurement and prediction accuracy.
- Conduct independent engineering review.
- Assess performance across different defect categories.
- Investigate integration with railway asset records.
- Review cybersecurity and deployment requirements.
- Obtain necessary operational approvals.

## Phase 7 — Submission and Demonstration

Planned.

- Complete technical documentation.
- Prepare reproducible demonstration datasets.
- Document test and evaluation results.
- Prepare solution architecture diagrams.
- Prepare technical proposal.
- Document innovation and engineering value.
- Develop a demonstration presentation.
- Prepare the Indian Railways RailTech submission package.

## Development Principles

1. Engineering evidence must take priority over impressive-looking predictions.
2. Missing measurements must remain distinguishable from zero.
3. Every analytical result should be traceable.
4. Synthetic data must be clearly labelled.
5. Models must be independently evaluated before operational use.
6. Railway safety procedures must never be overridden by software outputs.
