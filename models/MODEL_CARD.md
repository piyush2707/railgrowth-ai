
# RailGrowth AI — Model Card

## 1. Overview

RailGrowth AI is an analytical platform for studying defect progression in railway rails and welds using repeated Ultrasonic Flaw Detection (USFD) inspection records.

The project aims to support predictive maintenance through historical measurement analysis, statistical modelling, uncertainty estimation, and transparent maintenance prioritisation.

## 2. Intended Use

The system is designed to support:

- Comparison of repeated inspections at the same physical rail location.
- Analysis of measured defect-size changes.
- Estimation of observed defect growth rates.
- Statistical assessment of growth-rate uncertainty.
- Screening and prioritisation of locations for engineering review.
- Identification of insufficient or inconsistent inspection data.

## 3. Current Analytical Components

| Component | Method |
|---|---|
| Data ingestion | CSV loading and structured validation |
| Preprocessing | Data cleaning and standardisation |
| Location matching | Rail identity and chainage-based grouping |
| Growth analysis | Historical measurement comparison |
| Uncertainty analysis | Linear regression confidence intervals |
| Priority analysis | Normalised size and growth screening index |
| Explainability | Contribution-based score explanations |

## 4. Input Data

The intended input includes:

- Inspection date and inspection identifier.
- Section, track and chainage information.
- Rail and weld identifiers where available.
- Defect classification.
- Measured defect dimensions.
- Signal amplitude and diagnostic parameters.
- Traffic loading information.
- Maintenance history.

Missing optional measurements must not be silently converted to zero.

## 5. Statistical Assumptions

The current growth analysis compares available physical defect-size measurements over time.

The uncertainty module uses linear regression to estimate a growth-rate confidence interval when at least three valid measurements on distinct dates are available.

These estimates assume that a linear relationship is a reasonable approximation over the observed period.

Actual defect propagation may be nonlinear and influenced by traffic loading, material condition, geometry, environment and maintenance interventions.

## 6. Synthetic Demonstration Data

The repository includes synthetic inspection records for software demonstration and automated testing.

These records are not Indian Railways operational measurements.

Results obtained from synthetic data must not be presented as evidence of real-world predictive accuracy.

## 7. Validation Requirements

Before operational use, the system requires:

- Validation against authorised historical USFD inspection records.
- Verification of repeated-location matching accuracy.
- Assessment of measurement repeatability and inspection variability.
- Comparison of predicted progression with subsequent inspections.
- Evaluation across different defect categories and track conditions.
- Calibration of uncertainty estimates.
- Independent review by qualified railway engineering personnel.

## 8. Limitations

- Signal amplitude is not automatically equivalent to physical defect size.
- Location matching may be uncertain when rail identifiers or chainage measurements are incomplete.
- A measured decrease does not necessarily mean that a defect has physically reduced.
- Linear growth estimates may not represent future defect behaviour.
- The priority index is not a calibrated probability of failure.
- No operational safety threshold is established by this project.

## 9. Safety and Responsibility

RailGrowth AI is intended as an engineering decision-support system.

It must not independently declare a rail safe, override prescribed railway inspection procedures, or replace qualified engineering judgement.

All maintenance and replacement decisions must follow applicable Indian Railways standards, instructions and authorised engineering processes.

## 10. Model Development Status

Current status: Early development.

The repository contains analytical software components and synthetic demonstration data.

Operational model training, calibration, independent validation and deployment approval remain future requirements.
