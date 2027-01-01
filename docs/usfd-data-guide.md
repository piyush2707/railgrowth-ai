
# USFD Inspection Data Guide

## 1. Purpose

This guide describes the inspection data expected by RailGrowth AI for historical railway defect analysis.

The platform is designed to compare repeated inspections of the same physical rail or weld location.

## 2. Supported Input Format

The current ingestion module accepts CSV files.

Each row should represent one inspection observation.

The recommended fields include:

| Field | Description |
|---|---|
| inspection_id | Unique inspection record identifier |
| inspection_date | Date of inspection |
| section_id | Railway section identifier |
| track_id | Track identification |
| chainage_m | Location in metres |
| rail_id | Rail identification |
| rail_type | Rail section or type |
| rail_side | Left, right or centre |
| weld_id | Associated weld identifier |
| defect_id | Source defect identifier |
| defect_type | Defect classification |
| size_mm | Measured defect size |
| signal_amplitude | Recorded signal amplitude |
| amplitude_unit | Signal measurement unit |
| axle_load_tonnes | Recorded axle load |
| cumulative_gross_tonnage | Cumulative traffic loading |
| inspection_run | Inspection sequence number |
| source_reference | Origin of the record |

## 3. Measurement Requirements

Physical defect dimensions should be recorded with their measurement units.

Signal amplitude must retain its original unit and measurement context.

Do not convert signal amplitude directly into defect size without a validated engineering calibration method.

## 4. Historical Inspection Records

For progression analysis, multiple observations should refer to the same physical location.

Where possible, maintain consistent:

- Section identifiers.
- Track identifiers.
- Rail identifiers.
- Chainage references.
- Rail-side information.
- Weld identifiers.
- Defect classifications.

Inspection dates must accurately represent when measurements were collected.

## 5. Missing Values

Missing optional measurements should remain missing.

For example:

- Unknown defect size must not be recorded as zero.
- Unavailable traffic loading must not be estimated without evidence.
- Missing weld identifiers should remain blank.
- Missing signal amplitude must not be fabricated.

Records missing essential matching information may require manual review.

## 6. Data Quality Checks

Before analysis, check:

1. Inspection identifiers are unique.
2. Inspection dates are valid.
3. Chainage values are non-negative.
4. Physical defect sizes are non-negative.
5. Numeric measurements contain valid values.
6. Measurement units are consistent.
7. Duplicate observations are identified.
8. Inspection records use consistent railway location references.

## 7. Sample Dataset

The repository includes:

`data/samples/sample_inspections.csv`

This dataset contains synthetic inspection observations for demonstration and software testing.

It does not represent actual Indian Railways inspection records.

## 8. Data Schema

The structured JSON record definition is available at:

`data/schemas/usfd_schema.json`

The schema describes the expected structure of individual inspection records.

## 9. Operational Data Requirements

Before processing operational railway records, users must ensure:

- Data access is authorised.
- Railway location identifiers are reliable.
- Measurement units are documented.
- Inspection equipment information is available where possible.
- Sensitive railway infrastructure information is protected.
- Data quality issues are recorded and reviewed.

## 10. Important Engineering Note

USFD signal characteristics and physical defect dimensions are different types of information.

RailGrowth AI preserves this distinction. Any future relationship between signal characteristics and physical defect measurements must be established through validated engineering evidence.
