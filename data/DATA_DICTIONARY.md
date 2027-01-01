
# USFD Inspection Data Dictionary

## 1. Purpose

This document defines the fields used by RailGrowth AI to represent railway rail and weld inspection records.

The data structure supports:
- Comparing repeated inspections.
- Identifying the same defect across inspection runs.
- Measuring changes in recorded defect dimensions.
- Studying signal and diagnostic variations.
- Analysing traffic and maintenance context.

## 2. Field Definitions

| Field | Data type | Description |
|---|---|---|
| inspection_id | String | Unique identifier for an inspection record. |
| inspection_date | Date | Date on which the inspection was performed. Format: YYYY-MM-DD. |
| section_id | String | Railway section identifier. |
| track_id | String | Track or line identifier, such as UP or DN. |
| chainage_m | Number | Distance along the railway reference alignment, in metres. |
| rail_id | String | Identifier of the inspected rail. |
| rail_type | String | Rail section or specification. |
| rail_side | String | Position of the rail: left, right or centre. |
| weld_id | String | Identifier of the associated weld, when applicable. |
| defect_id | String | Identifier assigned to the detected defect. |
| defect_type | String | Classification of the detected defect. |
| size_mm | Number | Recorded defect dimension in millimetres, when available. |
| signal_amplitude | Number | Recorded USFD signal amplitude. |
| amplitude_unit | String | Unit associated with the signal amplitude. |
| axle_load_tonnes | Number | Relevant axle load in tonnes, when available. |
| cumulative_gross_tonnage | Number | Cumulative gross traffic tonnage, in the source-defined unit. |
| inspection_run | Integer | Sequential inspection run number, when available. |
| source_reference | String | Reference identifying the source dataset or record. |

## 3. Important Data Interpretation Rules

### Defect identity

A defect ID should be treated as a source-provided identifier, not automatic proof that two records describe the same physical defect.

Cross-inspection matching should consider:
- Railway section.
- Track identity.
- Chainage.
- Rail identity.
- Rail side.
- Weld identity, where applicable.
- Defect classification.
- Inspection history.

### Defect size

Defect dimensions should only be compared when their measurement definitions and units are compatible.

Missing measurements must remain missing. They must not be silently replaced with zero.

### Signal amplitude

Signal amplitude is an inspection measurement, not a direct measurement of physical crack size.

Changes in amplitude may be affected by inspection equipment, calibration, probe conditions, coupling, operator practice and other factors.

Amplitude trends must therefore be analysed separately from measured defect-size trends.

### Traffic loading

Traffic loading information may help explain defect progression.

Cumulative gross tonnage must use a consistent source-defined unit and reference period before comparisons are made.

### Inspection dates

Inspection records should be chronologically ordered before calculating growth rates.

Records with invalid dates or conflicting inspection histories require validation.

## 4. Missing and Uncertain Data

RailGrowth AI should:
- Preserve unavailable values as missing.
- Identify incomplete inspection histories.
- Report insufficient observations.
- Avoid unsupported growth estimates.
- Communicate uncertainty alongside predictions.

## 5. Sample Dataset

The file `samples/sample_inspections.csv` contains synthetic demonstration records.

These records are created for software development and testing. They are not actual Indian Railways measurements and must not be used as evidence of real-world model performance.

## 6. Data Integration Requirements

For operational deployment, the system should support authorised historical USFD records and, where available:

- Inspection equipment and calibration metadata.
- Inspection operator and procedure information.
- Rail and weld installation details.
- Maintenance and replacement history.
- Traffic loading history.
- Confirmed defect measurements and engineering assessments.

All operational data must be handled according to applicable railway data-access, security and confidentiality requirements.
