# DataMind-AI ? Project Context

## Project
DataMind-AI ? Agentic Decision Intelligence Platform.

Long-term product direction:
- Users upload their own datasets.
- Specialized agents profile datasets and detect data-quality issues.
- Findings include severity, evidence, and affected records.
- The platform proposes cleaning actions and waits for user approval.
- Approved changes are executed and validated separately.
- Analytical agents produce business insights and BI-ready outputs.

The Superstore dataset is the initial development and validation dataset,
not the product's permanent scope.

## Working rules
- Preserve the original raw dataset.
- Work incrementally and verify outputs before marking a phase complete.
- After every important phase, update this file with completed work, changed filenames, errors fixed, current status, and exact next step.
- When continuing in a new chat, read this file first.

## Dataset
- File: `data/raw/sample_-_superstore.xls`
- Worksheet: `Orders`
- Previously measured rows: 10,194
- Previously measured total Sales: 2,326,534.35
- Previously measured total Profit: 292,296.81

## Completed investigation
- Product ID / Product Name conflict report created.
- 32 Product IDs were flagged; 64 distinct product names were associated with them.
- Normalization using NFKC, whitespace cleanup, and casefold did not resolve the differences: 0 formatting-only IDs.
- All 32 flagged IDs remained within one Category and one Sub-Category each.
- Same-month investigation: 16 conflict events affecting 12 IDs.
- Same-day investigation: 1 event involving `FUR-FU-10004864` on `2025-12-12`.
- Financial exposure for records associated with flagged IDs:
  - 343 records
  - 330 orders
  - Sales: 97,934.61 (4.21%)
  - Profit: 13,328.83 (4.56%)
- Exposure is not proof of incorrect financial values or realized loss.
- The same-day case includes two different product names under the same Product ID. Root cause is not established; do not auto-correct.

## Existing report files
- `reports/product_id_name_conflicts.csv`
- `reports/product_conflict_impact.csv`
- `reports/product_id_name_financial_breakdown.csv`
- `reports/product_id_name_timeline.csv`
- `reports/product_id_same_day_conflicts.csv`
- `reports/product_id_same_month_conflicts.csv`

## Other existing root-level CSV files
- `same_day_duplicate_investigation.csv`
- `same_day_shipping_exceptions.csv`
- `same_day_shipping_review.csv`

These files existed before the current notebook creation step. Their relationship to the final deliverable still needs review.

## Current phase
Notebook creation.

## Files created in this phase
- `notebooks/01_Sales_Data_Quality_Investigation.ipynb`
- `PROJECT_CONTEXT.md`

## Current status
The notebook has been generated but has NOT yet been executed or validated. Do not mark it complete until execution succeeds and outputs are checked against the previous investigation.

## Errors fixed
- Created the missing `notebooks` directory.
- Created this project continuity document because it was absent.

## Exact next step
Execute the notebook from the project root, inspect any errors, validate its key metrics against the previously established results, then update this file with execution status and any fixes.


## Completed investigations ? 2026-11-26

### Same-Day Duplicate Investigation
- Reviewed `same_day_duplicate_investigation.csv`.
- Report contains 20 rows representing 10 paired groups.
- Compared normalized Order ID suffixes against the 28 Order ID prefix collision groups.
- Seven normalized suffix values overlap with the collision list.
- Six pairs have fully matching Order ID suffixes.
- The report investigates a broader similarity pattern; it must not be treated as an exact list of the 28 prefix collisions.
- No duplicate or fraudulent order has been conclusively established.

### Same-Day Shipping Reconciliation
- Reviewed `same_day_shipping_exceptions.csv` (24 product-level rows).
- Reviewed `same_day_shipping_review.csv` (12 order-level records).
- Aggregated exceptions to order level and compared the two reports.
- Previous investigation output indicated 12 matching orders and total Sales of 3,455.434.
- Original workbook validation was performed; retain the detailed console output as supporting evidence.
- A one-calendar-day difference between Order Date and Ship Date does not establish an SLA violation because timestamps and the applicable SLA are unavailable.
- No original source data or investigation CSVs were modified.

## Current status
- Product ID conflict investigation completed.
- Order ID prefix collision investigation completed.
- Same-day duplicate report interpretation completed.
- Shipping report reconciliation completed, subject to retaining its detailed validation output.
- Original raw workbook preserved.

## Exact next step
- Review and execute `notebooks/01_Sales_Data_Quality_Investigation.ipynb`, if not already validated.
- Verify notebook metrics against the investigation reports.
- Then prepare the final cleaned-data methodology and Power BI dashboard requirements.


## Completed Phase: Dataset Profiler (2026-11-26)

### Implemented
- `src/datamind/profiling/profiler.py`
- `src/datamind/profiling/__init__.py`
- `tests/test_profiler.py`
- `pyproject.toml`
- `requirements.txt`

### Capabilities
- `profile_dataframe(df)`
- `profile_csv(path, **read_csv_kwargs)`
- `profile_excel(path, sheet_name=0, engine="calamine", **read_excel_kwargs)`
- Column-level dtype, non-null count, missing count, missing percentage,
  unique count, and unique percentage.
- Dataset-level row count, column count, exact duplicate-row count,
  and deep memory usage.
- Profile results can be serialized through `to_dict()`.

### Dependencies
- pandas
- python-calamine
- openpyxl
- pytest (development)

### Automated Tests
- 10 tests passed.
- CSV and DataFrame profiling tests passed.
- Excel tests currently cover generated `.xlsx` test data.
- A dedicated automated `.xls` test has not yet been added.

### Real Superstore Validation
Source: `data/raw/sample_-_superstore.xls`
Excel engine: `calamine`

| Worksheet | Rows | Columns | Exact duplicate rows |
|---|---:|---:|---:|
| Orders | 10,194 | 21 | 0 |
| People | 4 | 2 | 0 |
| Returns | 296 | 2 | 0 |

Orders profiling:
- Missing values: 0 in all 21 columns.
- Row ID unique count: 10,194.
- Customer ID unique count: 804.
- Customer Name unique count: 800.
- No Customer ID maps to multiple Customer Names in the validation check.
- Product ID unique count: 1,862.
- Product Name unique count: 1,849.
- 32 Product IDs map to multiple Product Names.
- Returns contains 296 records, all with Returned = Yes.

Important interpretation:
- `duplicate_row_count` measures exact full-row duplicates only.
- It does not detect business-key duplicates, identifier conflicts,
  or referential-integrity problems.
- `unique_pct` is calculated relative to non-null values.
- Zero missing values and zero exact duplicate rows do not imply
  that the dataset has no data-quality issues.
- Product ID / Product Name conflicts remain unresolved.
  Do not automatically rename products or modify source records.
- Profiling did not modify the original workbook.

### Current Status
- [x] DataFrame Profiler
- [x] CSV Profiler
- [x] Excel Profiler implementation
- [x] 10 automated tests passed
- [x] Real `.xls` Superstore profiling validated
- [ ] Dedicated automated `.xls` test
- [x] PROJECT_CONTEXT continuity update
- [ ] Generic Data Quality Detection Engine

### Exact Next Step
Design and implement the generic Data Quality Detection Engine.
Separate detection, evidence, recommendations, approval, and execution.
Do not implement automatic data cleaning as part of detection.

### Existing Work Still Requiring Review
The earlier investigation notebook
`notebooks/01_Sales_Data_Quality_Investigation.ipynb`
was previously recorded as generated but not yet executed and validated.
Its status must be checked separately; do not assume it was completed
by the Profiler validation.
