import pandas as pd
import pytest

from datamind.detection.models import Severity
from datamind.detection.rules.missing_values import MissingValuesRule


def test_detects_missing_values():
    df = pd.DataFrame({
        "sales": [100, None, 300, None],
        "profit": [10, 20, 30, 40],
    })

    findings = MissingValuesRule().detect(df)

    assert len(findings) == 1
    assert findings[0].column == "sales"
    assert findings[0].affected_rows == 2
    assert findings[0].severity == Severity.HIGH


def test_returns_no_findings_without_missing_values():
    df = pd.DataFrame({"sales": [100, 200, 300]})
    assert MissingValuesRule().detect(df) == []


def test_detects_all_missing_column():
    df = pd.DataFrame({"sales": [None, None, None]})
    findings = MissingValuesRule().detect(df)

    assert len(findings) == 1
    assert findings[0].severity == Severity.CRITICAL
    assert findings[0].affected_rows == 3


def test_detects_pandas_missing_values():
    df = pd.DataFrame({"value": [1, pd.NA, 3, float("nan")]})
    findings = MissingValuesRule().detect(df)

    assert len(findings) == 1
    assert findings[0].affected_rows == 2


def test_rule_does_not_modify_original_dataframe():
    df = pd.DataFrame({"sales": [100, None, 300]})
    original = df.copy(deep=True)

    MissingValuesRule().detect(df)

    pd.testing.assert_frame_equal(df, original)


def test_rejects_invalid_input():
    with pytest.raises(TypeError):
        MissingValuesRule().detect([1, 2, 3])


def test_rule_id_is_stable():
    assert MissingValuesRule.rule_id == "missing_values"


def test_empty_dataframe():
    assert MissingValuesRule().detect(pd.DataFrame()) == []


def test_non_numeric_index():
    df = pd.DataFrame(
        {"sales": [100, None]},
        index=["first", "second"],
    )

    findings = MissingValuesRule().detect(df)

    assert len(findings) == 1
    assert findings[0].affected_rows == 1
def test_affected_row_indices_use_zero_based_positions():
    df = pd.DataFrame(
        {"sales": [100, None, 300, None]},
        index=["first", "third", "fifth", "seventh"],
    )

    findings = MissingValuesRule().detect(df)

    assert len(findings) == 1

    evidence = findings[0].evidence

    assert evidence.affected_row_indices == (1, 3)
    assert evidence.details["row_reference"] == "zero_based_position"
    assert evidence.details["column"] == "sales"

def test_handles_duplicate_column_names():
    df = pd.DataFrame(
        [
            ["Retail", "Retail"],
            ["Retail", None],
            ["Retail", "Retail"],
        ],
        columns=["Customer Type", "Customer Type"],
    )

    findings = MissingValuesRule().detect(df)

    assert len(findings) == 1
    assert findings[0].column == "Customer Type"
    assert findings[0].affected_rows == 1
    assert findings[0].evidence.details["column_position"] == 1


def test_reports_missing_values_in_each_duplicate_column():
    df = pd.DataFrame(
        [
            [None, "Retail"],
            ["Retail", None],
            ["Retail", "Retail"],
        ],
        columns=["Customer Type", "Customer Type"],
    )

    findings = MissingValuesRule().detect(df)

    assert len(findings) == 2
    assert [
        finding.evidence.details["column_position"]
        for finding in findings
    ] == [0, 1]


def test_duplicate_column_detection_does_not_modify_dataframe():
    df = pd.DataFrame(
        [
            ["Retail", None],
            ["Retail", "Retail"],
        ],
        columns=["Customer Type", "Customer Type"],
    )

    original = df.copy(deep=True)

    MissingValuesRule().detect(df)

    pd.testing.assert_frame_equal(df, original)

def test_evidence_indices_not_truncated_at_exactly_20_missing_values():
    import pandas as pd

    from datamind.detection.rules.missing_values import MissingValuesRule

    df = pd.DataFrame({"value": [None] * 20 + [1]})

    findings = MissingValuesRule().detect(df)

    assert len(findings) == 1
    evidence = findings[0].evidence
    assert len(evidence.affected_row_indices) == 20
    assert evidence.affected_row_indices_truncated is False


def test_evidence_indices_truncated_above_20_missing_values():
    import pandas as pd

    from datamind.detection.rules.missing_values import MissingValuesRule

    df = pd.DataFrame({"value": [None] * 21 + [1]})

    findings = MissingValuesRule().detect(df)

    assert len(findings) == 1
    evidence = findings[0].evidence
    assert len(evidence.affected_row_indices) == 20
    assert evidence.affected_row_indices_truncated is True
