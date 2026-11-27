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
- Design and implement the generic Data Quality Detection Engine.
- Keep detection separate from evidence, recommendations, approval, and execution.
- Do not perform automatic cleaning during detection.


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
- 11 tests passed.
- CSV and DataFrame profiling tests passed.
- Excel tests cover generated `.xlsx` test data and the real `.xls` Superstore workbook.
- A dedicated automated `.xls` test has been added and passed.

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
- [x] Dedicated automated `.xls` test
- [x] PROJECT_CONTEXT continuity update
- [ ] Generic Data Quality Detection Engine

### Exact Next Step
Design and implement the generic Data Quality Detection Engine.
Separate detection, evidence, recommendations, approval, and execution.
Do not implement automatic data cleaning as part of detection.

### Investigation Notebook Status
The original notebook has now been executed successfully and independently validated.
See the completed Notebook Validation phase below.


## Completed Phase: Investigation Notebook Validation (2026-11-26)

### Execution
- Original notebook: `notebooks/01_Sales_Data_Quality_Investigation.ipynb`
- Original notebook was preserved unchanged.
- Executed copy:
  `notebooks/executed/01_Sales_Data_Quality_Investigation_validated.ipynb`
- Executed using `jupyter nbconvert --execute`.
- 12 code cells executed successfully.
- 0 execution errors.
- Execution output was saved to a separate file.
- No raw source data or existing investigation reports were modified.

### Validation Results
The notebook independently recomputed its investigation metrics from
`data/raw/sample_-_superstore.xls`, worksheet `Orders`.

| Metric | Validated result |
|---|---:|
| Rows | 10,194 |
| Columns | 21 |
| Exact duplicate rows | 0 |
| Missing cells | 0 |
| Total Sales | 2,326,534.35 |
| Total Profit | 292,296.81 |
| Unique Orders | 5,111 |
| Unique Customers | 804 |
| Unique Product IDs | 1,862 |
| Product IDs with conflicting names | 32 |
| Distinct names across flagged IDs | 64 |
| Formatting-only conflicts | 0 |
| Conflicts remaining after normalization | 32 |
| IDs spanning multiple Categories | 0 |
| IDs spanning multiple Sub-Categories | 0 |
| Same-day conflict events | 1 |
| Same-month conflict events | 16 |
| Product IDs affected by same-month conflicts | 12 |
| Affected records | 343 |
| Affected orders | 330 |
| Affected Sales | 97,934.61 |
| Sales exposure | 4.21% |
| Affected Profit | 13,328.83 |
| Profit exposure | 4.56% |

### Case Study
- Product ID: `FUR-FU-10004864`
- Date: `2025-12-12`
- Two records contain two different product names for the same Product ID.
- Both records are in Furniture / Furnishings.
- The underlying cause remains unknown.
- Do not automatically correct either product name without an authoritative product master.

### Interpretation and Limitations
- All key investigation metrics matched the previously documented baseline.
- Financial exposure is not proof of incorrect financial values or realized loss.
- The notebook's successful execution validates reproducibility of these calculations,
  not the underlying correctness of every source-system business record.
- `MissingIDFieldWarning` was emitted because notebook cells lack IDs.
  It did not prevent execution; cell IDs can be normalized in a later maintenance pass.
- Windows event-loop and kernel transport warnings did not prevent execution.
- The original notebook and raw workbook remain preserved.

### Current Status
- [x] Original investigation notebook executed
- [x] 12/12 code cells executed
- [x] Zero notebook execution errors
- [x] Key metrics matched the documented baseline
- [x] Executed copy saved separately
- [x] Original notebook preserved
- [x] Raw workbook and existing reports preserved

### Exact Next Step
Design the generic Data Quality Detection Engine.
Keep detection, evidence, recommendations, approval, and execution as separate
responsibilities. Detection must not modify source data or perform automatic cleaning.

## Completed Phase: Generic Data Quality Detection Engine (2026-11-27)

### Architecture
- Implemented a generic DetectionEngine under `src/datamind/detection/engine.py`.
- Implemented a RuleRegistry for registering and iterating over detection rules.
- Defined the DetectionRule Protocol as the shared rule contract.
- The engine executes registered rules against a pandas DataFrame.
- Each rule receives its own deep copy of the input DataFrame to protect
  the original data from accidental modifications.
- The engine validates rule outputs and finding ownership before
  aggregating results into a DetectionReport.

### Shared Detection Models
Implemented in `src/datamind/detection/models.py`:

- Severity: INFO, LOW, MEDIUM, HIGH, CRITICAL.
- Evidence: affected row indices, sample values, statistics, and details.
- Recommendation: suggested action, rationale, and approval requirement.
- Finding: standardized data quality detection result.
- DetectionReport: aggregated findings, dataset dimensions, and executed rules.
- JSON-safe serialization through to_dict() methods.

### Implemented Detection Rules
- MissingValuesRule.
- DuplicateRowsRule.

Both rules are registered and executed through the generic DetectionEngine.

### Integration Tests
- Missing Values integration test:
  `tests/test_missing_values_integration.py`
- Duplicate Rows integration test:
  `tests/test_duplicate_rows_integration.py`

### Validation Results
- Duplicate Rows integration test: 1 passed.
- Full automated test suite: 47 passed in 1.40 seconds.
- No test failures in the reported run.

### Design Constraints
- Detection must not modify source data.
- Detection and recommendations remain separate from cleaning execution.
- Recommendations require approval by default.
- Duplicate-row detection reports evidence; it does not delete records.
- Existing investigation notebook and raw Superstore workbook remain preserved.

### Current Status
- [x] DataFrame Profiler
- [x] CSV Profiler
- [x] Excel Profiler
- [x] Original investigation notebook validation
- [x] Generic Detection Engine
- [x] Rule Registry
- [x] Detection models and rule contract
- [x] Missing Values Rule
- [x] Duplicate Rows Rule
- [x] Integration tests for both rules
- [x] Full test suite: 47 passed

### Exact Next Step
Inspect the existing detection package and tests, then design the next
generic detection rule: Duplicate Values / Uniqueness Violations at the
column level.

Before implementation:
- Inspect existing profiling functionality to avoid duplicating it.
- Define the rule's behavior for nullable values and unique identifiers.
- Produce evidence and recommendations without modifying source data.
- Add unit and integration tests.
- Preserve the approval-based cleaning workflow.

The long-term product direction remains a multi-agent Data Intelligence
Platform, not a dataset-specific analysis script.

## Completed Phase: Column Uniqueness Detection (2026-11-27)

### Implementation
- Implemented ColumnUniquenessRule.
- Supports checking multiple configured columns.
- Detects repeated non-null values within individual columns.
- Ignores missing values when evaluating uniqueness.
- Reports duplicate groups and affected records.
- Provides evidence containing duplicate positions and sample values.
- Calculates severity based on affected percentage.
- Generates approval-required recommendations.
- Does not modify the original DataFrame.

### Tests
- Unit tests: tests/test_column_uniqueness_rule.py
- Integration tests: tests/test_column_uniqueness_integration.py

### Validation Results
- Column Uniqueness unit and integration tests: 18 passed.
- Full automated test suite: 65 passed in 1.44 seconds.
- Zero test failures.
- Existing profiling and detection functionality remains operational.

### Current Status
- [x] DataFrame Profiler
- [x] CSV Profiler
- [x] Excel Profiler
- [x] Original investigation notebook validation
- [x] Generic Detection Engine
- [x] Rule Registry
- [x] Shared detection models
- [x] Missing Values Rule
- [x] Duplicate Rows Rule
- [x] Column Uniqueness Rule
- [x] Integration tests for detection rules
- [x] Full test suite: 65 passed

### Exact Next Step
Inspect the existing detection package and project context, then design the next generic data-quality detection rule.

Before implementation:
- Inspect existing models, rules, registry, and tests.
- Define detection behavior and edge cases.
- Establish evidence and severity criteria.
- Keep detection separate from cleaning execution.
- Require approval for proposed cleaning actions.
- Add comprehensive unit and integration tests.
- Run the full test suite after implementation.

The long-term product direction remains a multi-agent Data Intelligence Platform, not a dataset-specific analysis script.

## Latest Validation Update (2026-11-27)

### Detection Foundation Verification
- Missing Values, Duplicate Rows, and Column Uniqueness rules are implemented.
- All three rules integrate with the generic DetectionEngine.
- Row evidence uses zero-based physical row positions, independent of the DataFrame index.
- Detection does not modify source data.
- Cleaning recommendations require approval.

### Latest Test Results
- Full automated test suite: **68 passed in 1.48 seconds**.
- Zero failures.
- All profiler, detection engine, registry, rule, and integration tests passed.

### Current Project Status
The profiling foundation and initial data-quality detection foundation are complete.

### Next Step
Design and implement the next generic data-quality detection rule, with defined edge cases, evidence, severity, unit tests, and integration tests. Preserve the approval-based cleaning workflow and multi-agent Data Intelligence Platform direction.

## Latest Development Update (2026-11-27)

### Completed Work

#### 1. Constant Columns Detection
- Implemented ConstantColumnsRule.
- Added unit tests and DetectionEngine integration tests.
- Handles duplicate column labels by physical column position.
- Handles mixed scalar types and multiple missing-value types.
- Ignores all-null columns and single-row datasets.
- Calculates severity based on affected column percentage.
- Cleaning recommendations require approval.

#### 2. Column Uniqueness Detection
- Completed ColumnUniquenessRule.
- Supports multiple configured columns.
- Detects duplicate non-null values.
- Reports duplicate positions and sample values.
- Rejects ambiguous DataFrame column names.
- Rejects ambiguous column names even in empty DataFrames.
- Does not modify original data.

#### 3. Missing Values Improvements
- Updated MissingValuesRule to process columns by physical position.
- Supports DataFrames containing duplicate column names.
- Reports missing values independently for each duplicate column.
- Includes column_position in evidence.
- Preserves source DataFrame integrity.

### Latest Validation Results

- Column Uniqueness unit tests: 20 passed.
- Full automated test suite: 92 passed in 1.43 seconds.
- Zero test failures.
- DetectionEngine integration tests passed.
- Existing detection rules remain operational.

### Git Status

Modified files:
- src/datamind/detection/rules/column_uniqueness.py
- src/datamind/detection/rules/missing_values.py
- tests/test_column_uniqueness_rule.py
- tests/test_missing_values_rule.py

Untracked files:
- src/datamind/detection/rules/constant_columns.py
- tests/test_constant_columns_integration.py
- tests/test_constant_columns_rule.py

No changes have been staged, committed, or pushed.

### Current Detection Foundation

- [x] Missing Values Rule
- [x] Duplicate Rows Rule
- [x] Column Uniqueness Rule
- [x] Constant Columns Rule
- [x] Detection Engine integration
- [x] Duplicate column label handling
- [x] Source data preservation
- [x] Approval-based cleaning recommendations
- [x] Full regression suite: 92 passed

### Exact Next Step

Review the complete Detection Foundation and identify the next
high-value generic data-quality detection rule.

Before implementation:
- Inspect existing rules to avoid duplicated functionality.
- Define detection behavior and edge cases.
- Establish evidence and severity criteria.
- Preserve the generic DetectionEngine architecture.
- Keep detection separate from cleaning execution.
- Require approval for proposed cleaning actions.
- Add comprehensive unit and integration tests.

The long-term product direction remains a multi-agent
Data Intelligence Platform, not a dataset-specific analysis script.
