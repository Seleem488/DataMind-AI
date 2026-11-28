
import pandas as pd
import pytest

from datamind.detection.models import Severity
from datamind.detection.rules.whitespace_only_values import (
    WhitespaceOnlyValuesRule,
)


def test_detects_whitespace_only_values():
    df = pd.DataFrame({
        "name": ["Ali", "   ", "Mona", "\t", "\n"]
    })

    findings = WhitespaceOnlyValuesRule().detect(df)

    assert len(findings) == 1
    assert findings[0].column == "name"
    assert findings[0].affected_rows == 3
    assert findings[0].evidence.affected_row_indices == (1, 3, 4)
    assert findings[0].evidence.statistics["whitespace_only_count"] == 3


@pytest.mark.parametrize(
    "value",
    [None, float("nan"), pd.NA, ""],
)
def test_ignores_missing_and_empty_values(value):
    df = pd.DataFrame({"name": ["Ali", value, "Mona"]})

    assert WhitespaceOnlyValuesRule().detect(df) == []


def test_ignores_values_containing_non_whitespace_text():
    df = pd.DataFrame({
        "name": [" Ali ", "A\t", "\nBob", "0", "False"]
    })

    assert WhitespaceOnlyValuesRule().detect(df) == []


def test_ignores_non_string_values():
    df = pd.DataFrame({
        "value": [0, 1, 2, 3.5, True]
    })

    assert WhitespaceOnlyValuesRule().detect(df) == []


def test_detects_whitespace_only_values_in_object_column():
    df = pd.DataFrame({
        "value": pd.Series([" ", 10, "\t"], dtype=object)
    })

    findings = WhitespaceOnlyValuesRule().detect(df)

    assert len(findings) == 1
    assert findings[0].affected_rows == 2
    assert findings[0].evidence.affected_row_indices == (0, 2)


def test_handles_duplicate_column_names():
    df = pd.DataFrame(
        [
            [" ", "Ali"],
            ["Mona", "\t"],
            ["Bob", "Sara"],
        ],
        columns=["name", "name"],
    )

    findings = WhitespaceOnlyValuesRule().detect(df)

    assert len(findings) == 2
    assert [
        finding.evidence.details["column_position"]
        for finding in findings
    ] == [0, 1]


def test_empty_dataframe():
    assert WhitespaceOnlyValuesRule().detect(
        pd.DataFrame(columns=["name"])
    ) == []


def test_rejects_invalid_input():
    with pytest.raises(TypeError):
        WhitespaceOnlyValuesRule().detect(["Ali", " "])


def test_does_not_modify_dataframe():
    df = pd.DataFrame({"name": ["Ali", "   ", "Mona"]})
    original = df.copy(deep=True)

    WhitespaceOnlyValuesRule().detect(df)

    pd.testing.assert_frame_equal(df, original)


def test_recommendation_requires_approval():
    df = pd.DataFrame({"name": [" ", "Ali"]})

    finding = WhitespaceOnlyValuesRule().detect(df)[0]

    assert finding.recommendation.requires_approval is True


def test_evidence_indices_truncated_above_20():
    df = pd.DataFrame({"name": [" "] * 21 + ["Ali"]})

    finding = WhitespaceOnlyValuesRule().detect(df)[0]

    assert len(finding.evidence.affected_row_indices) == 20
    assert finding.evidence.affected_row_indices_truncated is True


def test_sample_values_truncated_above_10():
    values = [" "] * 11 + ["Ali"]
    df = pd.DataFrame({"name": values})

    finding = WhitespaceOnlyValuesRule().detect(df)[0]

    assert len(finding.evidence.sample_values) == 10
    assert finding.evidence.sample_values_truncated is True


def test_exact_evidence_limits_are_not_truncated():
    df = pd.DataFrame({"name": [" "] * 10 + ["Ali"]})

    finding = WhitespaceOnlyValuesRule().detect(df)[0]

    assert len(finding.evidence.affected_row_indices) == 10
    assert finding.evidence.affected_row_indices_truncated is False
    assert len(finding.evidence.sample_values) == 10
    assert finding.evidence.sample_values_truncated is False


def test_severity_uses_affected_row_percentage():
    df = pd.DataFrame({"name": [" "] * 6 + ["Ali"] * 4})

    finding = WhitespaceOnlyValuesRule().detect(df)[0]

    assert finding.severity == Severity.CRITICAL
