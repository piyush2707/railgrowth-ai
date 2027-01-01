
# RailGrowth AI — Analytical Methodology

## 1. Objective

The objective of RailGrowth AI is to analyse repeated USFD inspection records and identify how railway rail and weld defects change over time.

The system focuses on five analytical stages:

1. Physical location matching.
2. Historical defect measurement comparison.
3. Growth-rate estimation.
4. Statistical uncertainty assessment.
5. Maintenance prioritisation.

## 2. Physical Location Matching

Inspection records from different runs must refer to the same physical railway location before their measurements can be compared.

The matching process considers:

- Railway section identifier.
- Track identifier.
- Rail identifier.
- Rail side.
- Weld identifier, where available.
- Defect classification.
- Chainage measurement.

A configurable chainage tolerance allows small location measurement differences.

For example, observations at chainage 1250.0 m and 1250.4 m may be grouped when the configured tolerance is 1.0 m and their other matching attributes agree.

Observations from the same inspection date are kept in separate groups to avoid treating duplicate same-run records as successive inspections.

Location matching is an analytical association, not proof that two signals represent the same physical defect. Ambiguous matches require review.

## 3. Observed Defect Growth

For each matched location, the system identifies the earliest and latest valid physical defect-size measurements.

Let:

- \(S_0\) = initial measured defect size in millimetres.
- \(S_1\) = latest measured defect size in millimetres.
- \(t_0\) = initial inspection date.
- \(t_1\) = latest inspection date.
- \(\Delta t\) = elapsed time in days.

Observed measurement change:

\[
\Delta S = S_1-S_0
\]

Average observed growth rate:

\[
G = \frac{S_1-S_0}{t_1-t_0}
\]

Annualised growth rate:

\[
G_{\text{year}} = G \times 365.25
\]

A positive value indicates an increase in measured size.

A negative value indicates a decrease in measured size.

A zero value indicates no observed change.

These values describe changes in recorded measurements. They do not independently establish the physical growth or reduction of a defect.

## 4. Growth-Rate Uncertainty

Where at least three valid measurements exist on distinct inspection dates, the uncertainty module fits a linear regression model.

The regression is represented as:

\[
S(t)=\beta_0+\beta_1t+\epsilon
\]

Where:

- \(S(t)\) is the measured defect size.
- \(\beta_0\) is the regression intercept.
- \(\beta_1\) is the estimated growth rate.
- \(t\) is elapsed time.
- \(\epsilon\) represents unexplained measurement variation.

The estimated slope is:

\[
\hat{\beta}_1
\]

A confidence interval is calculated using the regression standard error and the Student's t distribution:

\[
\hat{\beta}_1 \pm
t_{1-\alpha/2,n-2}\,SE(\hat{\beta}_1)
\]

Here, \(n\) is the number of valid measurements and \(1-\alpha\) is the confidence level.

The current implementation uses a 95% confidence level by default.

The interval reflects statistical uncertainty under the regression assumptions. It does not account automatically for all USFD measurement errors, inspection-system changes or operational conditions.

## 5. Maintenance Priority Screening

The current screening method combines two normalised components:

- Latest measured defect size.
- Observed annualised growth rate.

Let:

- \(S\) = latest measured defect size.
- \(S_r\) = engineering reference size.
- \(G\) = observed annualised growth rate.
- \(G_r\) = engineering reference growth rate.

Normalised size:

\[
C_s=\min\left(1,\max\left(0,\frac{S}{S_r}\right)\right)
\]

Normalised growth:

\[
C_g=\min\left(1,\max\left(0,\frac{G}{G_r}\right)\right)
\]

Screening index:

\[
P=100(0.5C_s+0.5C_g)
\]

The resulting index ranges from 0 to 100 when both measurements are available.

The reference values must be explicitly supplied and approved by qualified railway engineers.

The equal weighting is a transparent initial design choice, not a validated engineering risk model.

## 6. Explainability

The screening index is decomposed into two contributions:

\[
P_s=50C_s
\]

\[
P_g=50C_g
\]

The system reports:

- Size contribution.
- Growth contribution.
- Which component contributes more.
- Whether sufficient measurements are available.

This makes the calculation traceable and easier to review.

## 7. Missing and Invalid Data

The analytical pipeline must distinguish missing information from measured zero values.

Examples:

- Missing defect size is not interpreted as zero.
- Invalid dates are rejected.
- Negative physical defect sizes are rejected.
- Non-finite measurements are rejected by analytical modules.
- Insufficient histories are reported rather than assigned invented growth rates.

## 8. Traffic and Maintenance Context

Traffic loading and maintenance history are important variables for future predictive modelling.

Potential variables include:

- Axle load.
- Cumulative gross tonnage.
- Time since previous inspection.
- Maintenance interventions.
- Rail type and weld characteristics.
- Inspection equipment and calibration information.

These variables must be obtained from authorised and reliable records before their influence can be modelled.

## 9. Future Predictive Modelling

Future development may introduce:

- Nonlinear defect progression models.
- Traffic-adjusted growth models.
- Defect-category-specific models.
- Survival analysis and remaining-life estimation.
- Anomaly detection.
- Model calibration and prediction intervals.

These methods require sufficient representative historical records and independent validation against subsequent inspection outcomes.

## 10. Engineering Interpretation

All analytical results are intended to support engineering assessment.

The current system does not establish rail failure probabilities, determine safe operating limits or replace prescribed Indian Railways inspection and maintenance procedures.
