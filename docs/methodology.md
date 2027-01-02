
# RailGrowth AI — Analytical Methodology

## 1. Objective

RailGrowth AI analyses repeated Ultrasonic Flaw Detection (USFD) inspection records to identify changes in railway rail and weld defect measurements.

The analytical pipeline currently covers:

1. Physical location matching.
2. Historical defect measurement comparison.
3. Observed growth-rate estimation.
4. Statistical growth uncertainty.
5. Traffic exposure analysis.
6. Traffic-normalised descriptive growth.
7. Statistical defect-size forecasting.
8. Historical forecast backtesting and evaluation.
9. Maintenance priority screening.
10. Explainable analytical outputs.

The platform is designed as engineering decision support, not an automated railway safety authority.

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

Location matching is an analytical association, not proof that two signals represent the same physical defect. Ambiguous matches require engineering review.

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

The interval reflects statistical uncertainty under the regression assumptions. It does not automatically account for all USFD measurement errors, inspection-system changes or operational conditions.

## 5. Traffic Exposure Analysis

Traffic exposure is calculated from cumulative gross tonnage records associated with matched defect locations.

For consecutive observations:

\[
\Delta T_i = T_i-T_{i-1}
\]

Where:

- \(T_i\) is the current cumulative gross tonnage.
- \(T_{i-1}\) is the previous recorded cumulative gross tonnage.
- \(\Delta T_i\) is the observed traffic exposure increment.

The module identifies conditions including:

- Baseline observations.
- Positive traffic increments.
- No recorded increment.
- Cumulative tonnage decreases.
- Missing cumulative tonnage.
- Duplicate inspection dates.

Missing traffic values are not automatically converted to zero.

The source unit and consistency of cumulative gross tonnage must be established before interpreting results.

## 6. Traffic-Normalised Descriptive Growth

The traffic-normalised growth module compares observed defect-size change with cumulative traffic exposure over the available measurement period.

Let:

- \(S_0\) = initial valid defect-size measurement.
- \(S_1\) = latest valid defect-size measurement.
- \(T_0\) = initial valid cumulative gross tonnage.
- \(T_1\) = latest valid cumulative gross tonnage.

Observed size change:

\[
\Delta S=S_1-S_0
\]

Observed traffic exposure change:

\[
\Delta T=T_1-T_0
\]

Descriptive traffic-normalised ratio:

\[
R_T=\frac{\Delta S}{\Delta T}
\]

The ratio is calculated only when the available observations support a positive traffic exposure difference.

The implementation identifies conditions such as:

- Insufficient measurements.
- Duplicate inspection dates.
- Cumulative traffic decreases.
- Zero traffic exposure.
- Descriptive ratio availability.

This ratio is descriptive, not a causal estimate of traffic-induced defect growth. It is not a validated engineering propagation law.

## 7. Statistical Defect-Size Forecasting

The current forecasting baseline uses linear regression on historical defect-size measurements.

The model is represented as:

\[
S(t)=\beta_0+\beta_1t+\epsilon
\]

Where:

- \(S(t)\) is the predicted defect size.
- \(\beta_0\) is the fitted intercept.
- \(\beta_1\) is the estimated time-based slope.
- \(t\) is elapsed time.

At least four valid measurements on distinct inspection dates are required by the current forecasting implementation.

A requested forecast horizon is applied to the fitted trend to estimate a future defect-size measurement.

The forecasting module also calculates a Student's t-based prediction interval at the requested confidence level.

A prediction interval represents statistical uncertainty for a future observation under the model assumptions. It is not a guaranteed range for actual physical defect progression.

Linear extrapolation can be unsuitable when defect progression is nonlinear, inspection conditions change or measurements are inconsistent.

The forecast must therefore be interpreted alongside data quality, measurement history and engineering assessment.

## 8. Historical Forecast Backtesting

RailGrowth AI implements rolling-origin historical backtesting.

For each matched location:

1. Historical observations are ordered by inspection date.
2. A minimum training history is selected.
3. The model is fitted using earlier observations.
4. The next available observation is held out for evaluation.
5. The training window expands.
6. The process repeats while later observations remain available.

The implementation uses at least four training measurements by default.

For each evaluation, the system records:

- Location group identifier.
- Training measurement count.
- Training end date.
- Evaluation date.
- Forecast horizon.
- Predicted defect size.
- Actual observed defect size.
- Forecast status.

This approach evaluates forecasts against later historical observations rather than evaluating only the data used to fit the model.

Backtesting is not independent external validation. Performance on a limited or synthetic dataset cannot establish operational predictive reliability.

## 9. Forecast Evaluation Metrics

Forecast evaluation compares predicted defect sizes against corresponding observed measurements.

Let:

- \(y_i\) = actual observed defect size.
- \(\hat{y}_i\) = predicted defect size.
- \(n\) = number of valid forecast-observation pairs.

Mean Absolute Error:

\[
MAE=\frac{1}{n}\sum_{i=1}^{n}|y_i-\hat{y}_i|
\]

Root Mean Squared Error:

\[
RMSE=\sqrt{\frac{1}{n}\sum_{i=1}^{n}(y_i-\hat{y}_i)^2}
\]

Mean Absolute Percentage Error:

\[
MAPE=\frac{100}{n}\sum_{i=1}^{n}
\left|\frac{y_i-\hat{y}_i}{y_i}\right|
\]

MAPE excludes observations where the actual value is zero because percentage error is undefined for those observations.

The evaluator reports:

- Measurement count.
- MAE in millimetres.
- RMSE in millimetres.
- MAPE in percent.
- Evaluation status.

The backtest reporting module provides overall and per-location evaluation metrics.

Locations without valid forecast-observation pairs remain identifiable with an insufficient-observations status.

These metrics measure historical forecast accuracy. They do not establish safety, engineering suitability or guaranteed future performance.

## 10. Maintenance Priority Screening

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

The equal weighting is a transparent initial design choice, not a validated engineering risk model or probability of failure.

## 11. Explainability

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

## 12. Missing and Invalid Data

The analytical pipeline distinguishes missing information from measured zero values.

Examples:

- Missing defect size is not interpreted as zero.
- Invalid dates are rejected.
- Negative physical defect sizes are rejected.
- Non-finite measurements are rejected by analytical modules.
- Insufficient histories are reported rather than assigned invented growth rates.
- Missing traffic values are not fabricated.
- Invalid or inconsistent cumulative traffic records require review.

Data quality limitations must be considered before interpreting analytical outputs.

## 13. Further Predictive Research

The current linear forecasting baseline provides a foundation for additional research.

Potential future improvements include:

- Nonlinear defect progression models.
- Defect-category-specific forecasting.
- Maintenance intervention covariates.
- Traffic and axle-load covariates in predictive models.
- Survival analysis and remaining-life research.
- Anomaly detection.
- Calibrated prediction intervals.
- Independent external validation.

These methods require sufficient representative historical records, reliable measurement definitions and validation against subsequent inspection outcomes.

Traffic-normalised descriptive ratios must not be treated as validated predictive relationships.

## 14. Engineering Interpretation and Safety Limitations

All analytical results are intended to support qualified engineering assessment.

The current system:

- Does not establish rail failure probabilities.
- Does not determine safe operating limits.
- Does not certify railway infrastructure.
- Does not replace prescribed Indian Railways inspection or maintenance procedures.
- Does not establish a validated remaining service life.
- Does not independently prove physical defect propagation from changes in recorded measurements.

Forecasts and screening results must be reviewed against authorised inspection records, engineering standards and applicable railway procedures.

Operational deployment requires representative historical data, independent engineering validation, appropriate governance and formal acceptance by the responsible railway authorities.
