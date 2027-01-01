
# RailGrowth AI — System Architecture

## 1. Architecture Overview

RailGrowth AI follows a modular analytical architecture.

Each module performs a defined responsibility, allowing inspection data to move through ingestion, preprocessing, location matching, growth analysis, uncertainty estimation and maintenance prioritisation.

The architecture separates data handling from analytical calculations and presentation.

## 2. Processing Pipeline

```text
USFD Inspection Records
          |
          v
   Data Ingestion
          |
          v
   Schema Validation
          |
          v
     Preprocessing
          |
          v
  Physical Location Matching
          |
          v
   Defect Growth Analysis
          |
          v
 Statistical Uncertainty
          |
          v
 Maintenance Priority Index
          |
          v
  Explainable Results
          |
          v
 Engineering Review
```

## 3. Core Modules

### 3.1 Data Ingestion

Location: `engine/ingestion/`

Responsibilities:

- Load inspection records from CSV files.
- Check file availability and format.
- Validate records against the structured USFD schema.
- Report invalid or missing fields.

### 3.2 Data Preprocessing

Location: `engine/preprocessing/`

Responsibilities:

- Standardise text fields.
- Convert dates and numerical measurements.
- Preserve missing optional values.
- Reject invalid measurements and inconsistent records.

### 3.3 Physical Location Matching

Location: `engine/matching/`

Responsibilities:

- Group repeated observations using railway identity fields.
- Consider section, track, rail, side, weld and defect type.
- Apply a configurable chainage tolerance.
- Avoid relying exclusively on source defect identifiers.

### 3.4 Defect Growth Analysis

Location: `engine/growth/`

Responsibilities:

- Compare available defect-size measurements.
- Calculate observed changes.
- Estimate growth rates using elapsed time.
- Identify insufficient measurement histories.

### 3.5 Statistical Uncertainty

Location: `engine/uncertainty/`

Responsibilities:

- Estimate growth rates through linear regression.
- Calculate confidence intervals.
- Require at least three valid measurements on distinct dates.
- Identify cases where uncertainty cannot be estimated.

### 3.6 Maintenance Prioritisation

Location: `engine/risk/`

Responsibilities:

- Normalise measured defect size and observed growth.
- Calculate a transparent screening index.
- Identify records with insufficient information.

The screening index is not a failure probability or an approved safety threshold.

### 3.7 Explainability

Location: `engine/explainability/`

Responsibilities:

- Explain the contributions of defect size and growth.
- Provide readable reasons behind screening scores.
- Make insufficient-data conditions visible.

## 4. Data Storage

The repository separates data by purpose:

- `data/schemas/` — structured inspection record definitions.
- `data/samples/` — synthetic demonstration records.
- `data/DATA_DICTIONARY.md` — field definitions and measurement notes.

Operational railway records must only be used with appropriate authorisation and data protection controls.

## 5. Quality Assurance

Automated tests are maintained under:

`tests/unit/`

The test suite covers individual analytical components, input validation, missing measurements, invalid values and preservation of original input data.

GitHub Actions will be used to execute automated tests in the repository.

## 6. Deployment Architecture

The intended deployment consists of:

- A Python analytical engine.
- An API layer for submitting and retrieving analytical results.
- A web interface for visualising defect histories and maintenance priorities.
- Controlled data access for authorised railway personnel.

The static web interface and analytical backend are separate deployment components.

## 7. Future Integration

Potential future integrations include:

- Authorised USFD inspection databases.
- GPS and chainage-based railway location systems.
- Traffic and cumulative gross-tonnage records.
- Maintenance and replacement history.
- Railway asset management systems.

Integration depends on available interfaces, data quality, permissions and railway IT security requirements.

## 8. Safety Boundary

RailGrowth AI provides analytical evidence for engineering review.

It does not replace prescribed inspection procedures, railway safety standards, or decisions made by authorised railway engineers.
