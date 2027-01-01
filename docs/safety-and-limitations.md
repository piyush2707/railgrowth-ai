
# RailGrowth AI — Safety and Limitations

## 1. Purpose

RailGrowth AI is an analytical decision-support project for studying defect progression in railway rails and welds.

Its purpose is to help engineering personnel examine historical USFD records, identify changes in measured defect dimensions and organise locations for further assessment.

It is not an autonomous railway safety system.

## 2. No Automatic Safety Certification

The system must not independently:

- Declare a rail safe for continued operation.
- Declare a rail unsafe without authorised engineering assessment.
- Override prescribed USFD inspection procedures.
- Replace mandatory inspection or maintenance schedules.
- Authorise train movement.
- Authorise rail replacement or welding operations.
- Override railway engineering instructions or safety standards.

All safety-critical decisions remain with authorised railway personnel.

## 3. USFD Measurement Limitations

USFD measurements can vary due to:

- Inspection equipment and calibration.
- Probe characteristics and coupling conditions.
- Operator interpretation.
- Rail geometry and material properties.
- Defect orientation and location.
- Inspection conditions.
- Data recording and classification practices.

Signal amplitude must not be treated as a direct physical measurement of crack size unless an appropriate validated relationship has been established.

## 4. Location Matching Limitations

Historical inspection records may contain inconsistent:

- Rail identifiers.
- Chainage measurements.
- Track identifiers.
- Weld identifiers.
- Defect classifications.

A chainage tolerance can help accommodate small measurement differences, but it cannot guarantee that two observations represent the same physical defect.

Ambiguous location matches must be reviewed before their measurements are used for progression analysis.

## 5. Growth Estimation Limitations

The observed growth calculation uses the earliest and latest available valid measurements.

This provides an average historical measurement-change rate.

It does not guarantee that future defect progression will follow the same rate.

Defect propagation can be nonlinear and affected by changing traffic loads, material conditions, environmental factors and maintenance interventions.

A decrease in measured defect size must not automatically be interpreted as physical defect reduction.

## 6. Statistical Uncertainty Limitations

The current uncertainty method uses linear regression and requires at least three valid measurements on distinct dates.

Its confidence interval depends on statistical assumptions, including the suitability of a linear relationship over the observed period.

It does not automatically capture:

- Measurement-system uncertainty.
- Systematic inspection bias.
- Changes in inspection equipment.
- Location matching errors.
- Unrecorded maintenance interventions.
- All operational loading effects.

Confidence intervals must therefore be interpreted as statistical estimates rather than complete engineering uncertainty bounds.

## 7. Priority Index Limitations

The current priority index is a transparent screening calculation based on normalised defect size and observed growth.

It is not:

- A calibrated probability of rail failure.
- A remaining-service-life estimate.
- A prescribed railway defect classification.
- An approved replacement threshold.
- A substitute for engineering judgement.

Reference values and weighting require engineering review and validation before operational use.

## 8. Data Quality Requirements

Operational implementation requires reliable and authorised records.

Data should be checked for:

- Correct inspection dates.
- Consistent chainage references.
- Valid rail and weld identifiers.
- Measurement units.
- Inspection equipment details.
- Duplicate records.
- Missing measurements.
- Maintenance and replacement history.

Synthetic demonstration data must never be mixed with operational data without explicit labelling.

## 9. Operational Validation

Before any railway operational deployment, the project requires:

1. Validation against authorised historical USFD records.
2. Independent review of location-matching accuracy.
3. Evaluation of measurement repeatability.
4. Validation across defect categories and rail conditions.
5. Comparison of forecasts with later inspection outcomes.
6. Assessment of false-negative and false-positive cases.
7. Calibration of uncertainty estimates.
8. Cybersecurity and data-access review.
9. Approval by the appropriate railway engineering authorities.

## 10. Human Oversight

All outputs must be reviewed by qualified railway engineering personnel.

The platform should communicate:

- Available evidence.
- Missing information.
- Analytical assumptions.
- Uncertainty.
- Limitations.
- Reasons behind screening results.

No recommendation should conceal insufficient or unreliable data.

## 11. Current Development Status

RailGrowth AI is an early-stage research and development project.

Its current repository contains analytical software components and synthetic demonstration records.

It has not been certified, approved or validated for operational railway safety decisions.
