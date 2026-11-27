
import pandas as pd
import pytest

from datamind.detection.models import Severity
from datamind.detection.rules.constant_columns import ConstantColumnsRule


def test_detects_constant_column():
    df = pd.DataFrame({
        "Customer Type": ["Retail", "Retail", "Retail"],
        "Sales": [100, 200, 300],
    })

    findings = ConstantColumnsRule().detect(df)

    assert len(findings) == 1
    assert findings[0].column == "Customer Type"
    assert findings[0].rule_id == "constant_columns"
    assert findings[0].evidence.statistics["unique_value_count"] == 1


def test_ignores_columns_with_multiple_values():
    df = pd.DataFrame({
        "Customer Type": ["Retail", "Wholesale", "Retail"],
    })

    assert ConstantColumnsRule().detect(df) == []


def test_ignores_all_null_columns():
    df = pd.DataFrame({
        "Customer Type": [None, None, None],
    })

    assert ConstantColumnsRule().detect(df) == []


def test_detects_constant_column_with_missing_values():
    df = pd.DataFrame({
        "Customer Type": ["Retail", None, "Retail", None],
        "Sales": [100, 200, 300, 400],
    })

    findings = ConstantColumnsRule().detect(df)

    assert len(findings) == 1
    assert findings[0].column == "Customer Type"
    assert findings[0].evidence.statistics["missing_count"] == 2
    assert findings[0].evidence.statistics["constant_value_count"] == 2


def test_ignores_single_row_dataset():
    df = pd.DataFrame({
        "Customer Type": ["Retail"],
        "Sales": [100],
    })

    assert ConstantColumnsRule().detect(df) == []


def test_ignores_empty_dataframe():
    df = pd.DataFrame()

    assert ConstantColumnsRule().detect(df) == []


def test_does_not_modify_original_dataframe():
    df = pd.DataFrame({
        "Customer Type": ["Retail", "Retail", "Retail"],
        "Sales": [100, 200, 300],
    })

    original = df.copy(deep=True)

    ConstantColumnsRule().detect(df)

    pd.testing.assert_frame_equal(df, original)


def test_recommendation_requires_approval():
    df = pd.DataFrame({
        "Customer Type": ["Retail", "Retail", "Retail"],
        "Sales": [100, 200, 300],
    })

    findings = ConstantColumnsRule().detect(df)

    assert findings[0].recommendation.requires_approval is True


def test_severity_is_based_on_affected_column_percentage():
    df = pd.DataFrame({
        "A": [1, 1, 1],
        **{f"variable_{i}": [1, 2, 3] for i in range(18)},
    })

    findings = ConstantColumnsRule().detect(df)

    # 1 constant column out of 19 = 5.26%
    assert len(findings) == 1
    assert findings[0].severity == Severity.MEDIUM



def test_handles_duplicate_column_names():
    df = pd.DataFrame(
        [
            ["Retail", "Retail"],
            ["Retail", "Wholesale"],
            ["Retail", "Retail"],
        ],
        columns=["Customer Type", "Customer Type"],
    )

    findings = ConstantColumnsRule().detect(df)

    assert len(findings) == 1
    assert findings[0].evidence.details["column_position"] == 0


def test_detects_each_constant_column_with_duplicate_labels():
    df = pd.DataFrame(
        [
            ["Retail", "Retail"],
            ["Retail", "Retail"],
            ["Retail", "Retail"],
        ],
        columns=["A", "A"],
    )

    findings = ConstantColumnsRule().detect(df)

    assert len(findings) == 2
    assert [
        finding.evidence.details["column_position"]
        for finding in findings
    ] == [0, 1]


def test_handles_mixed_scalar_types():
    df = pd.DataFrame({
        "mixed": [1, "1", 1, "1"],
    })

    assert ConstantColumnsRule().detect(df) == []


def test_handles_multiple_missing_value_types():
    df = pd.DataFrame({
        "constant": [1, None, float("nan"), pd.NA, 1],
    })

    findings = ConstantColumnsRule().detect(df)

    assert len(findings) == 1
    assert findings[0].evidence.statistics["missing_count"] == 3
    assert findings[0].evidence.statistics["constant_value_count"] == 2


def test_severity_at_five_percent_boundary():
    df = pd.DataFrame({
        **{"constant": [1, 1, 1]},
        **{f"variable_{i}": [1, 2, 3] for i in range(19)},
    })

    findings = ConstantColumnsRule().detect(df)

    assert len(findings) == 1
    assert findings[0].severity == Severity.LOW


def test_severity_at_twenty_percent_boundary():
    df = pd.DataFrame({
        **{f"constant_{i}": [1, 1, 1] for i in range(4)},
        **{f"variable_{i}": [1, 2, 3] for i in range(16)},
    })

    findings = ConstantColumnsRule().detect(df)

    assert len(findings) == 4
    assert all(f.severity == Severity.MEDIUM for f in findings)


def test_severity_at_fifty_percent_boundary():
    df = pd.DataFrame({
        **{f"constant_{i}": [1, 1, 1] for i in range(10)},
        **{f"variable_{i}": [1, 2, 3] for i in range(10)},
    })

    findings = ConstantColumnsRule().detect(df)

    assert len(findings) == 10
    assert all(f.severity == Severity.HIGH for f in findings)
