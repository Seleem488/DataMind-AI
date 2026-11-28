import pandas as pd
import pytest

from datamind.detection.models import Severity
from datamind.detection.rules.column_uniqueness import (
    ColumnUniquenessRule,
)


def test_detects_duplicate_column_values():
    df = pd.DataFrame({
        "customer_id": [1, 2, 2, 3],
    })

    findings = ColumnUniquenessRule(
        columns=["customer_id"]
    ).detect(df)

    assert len(findings) == 1
    assert findings[0].rule_id == "column_uniqueness"
    assert findings[0].column == "customer_id"
    assert findings[0].affected_rows == 2
    assert findings[0].evidence.statistics["duplicate_count"] == 1
    assert findings[0].evidence.statistics["duplicate_value_count"] == 1


def test_returns_no_findings_for_unique_values():
    df = pd.DataFrame({"customer_id": [1, 2, 3]})

    assert ColumnUniquenessRule(
        ["customer_id"]
    ).detect(df) == []


def test_ignores_missing_values():
    df = pd.DataFrame({
        "email": ["a@test.com", None, "b@test.com", None],
    })

    assert ColumnUniquenessRule(["email"]).detect(df) == []


def test_counts_multiple_duplicate_groups():
    df = pd.DataFrame({
        "customer_id": [1, 1, 1, 2, 2, 3],
    })

    findings = ColumnUniquenessRule(
        ["customer_id"]
    ).detect(df)

    finding = findings[0]

    assert finding.affected_rows == 5
    assert finding.evidence.statistics["duplicate_count"] == 3
    assert finding.evidence.statistics["duplicate_value_count"] == 2


def test_detects_multiple_configured_columns():
    df = pd.DataFrame({
        "customer_id": [1, 1, 2],
        "email": ["a@test.com", "b@test.com", "b@test.com"],
    })

    findings = ColumnUniquenessRule(
        ["customer_id", "email"]
    ).detect(df)

    assert len(findings) == 2
    assert [finding.column for finding in findings] == [
        "customer_id", "email"
    ]


def test_evidence_contains_duplicate_positions():
    df = pd.DataFrame(
        {"customer_id": [10, 20, 10, 30, 20]},
        index=["a", "b", "c", "d", "e"],
    )

    findings = ColumnUniquenessRule(
        ["customer_id"]
    ).detect(df)

    assert findings[0].evidence.affected_row_indices == (0, 1, 2, 4)


def test_evidence_contains_duplicate_sample_values():
    df = pd.DataFrame({
        "customer_id": [10, 20, 10, 30, 20],
    })

    findings = ColumnUniquenessRule(
        ["customer_id"]
    ).detect(df)

    assert set(findings[0].evidence.sample_values) == {10, 20}


def test_rule_does_not_modify_original_dataframe():
    df = pd.DataFrame({
        "customer_id": [1, 1, 2],
    })
    original = df.copy(deep=True)

    ColumnUniquenessRule(["customer_id"]).detect(df)

    pd.testing.assert_frame_equal(df, original)


def test_rejects_invalid_input():
    with pytest.raises(TypeError):
        ColumnUniquenessRule(["customer_id"]).detect([1, 2, 3])


def test_rejects_empty_columns():
    with pytest.raises(ValueError):
        ColumnUniquenessRule([])


def test_rejects_invalid_column_names():
    with pytest.raises(ValueError):
        ColumnUniquenessRule(["customer_id", ""])


def test_rejects_duplicate_column_names():
    with pytest.raises(ValueError):
        ColumnUniquenessRule(["email", "email"])


def test_rejects_missing_dataframe_columns():
    df = pd.DataFrame({"sales": [100, 200]})

    with pytest.raises(ValueError):
        ColumnUniquenessRule(["customer_id"]).detect(df)


def test_handles_empty_dataframe():
    df = pd.DataFrame({"customer_id": []})

    assert ColumnUniquenessRule(
        ["customer_id"]
    ).detect(df) == []


def test_rule_id_is_stable():
    assert ColumnUniquenessRule.rule_id == "column_uniqueness"


def test_recommendation_requires_approval():
    df = pd.DataFrame({"id": [1, 1]})

    finding = ColumnUniquenessRule(["id"]).detect(df)[0]

    assert finding.recommendation.requires_approval is True


def test_severity_is_based_on_affected_percentage():
    df = pd.DataFrame({
        "id": [1, 1, 1, 2],
    })

    finding = ColumnUniquenessRule(["id"]).detect(df)[0]

    assert finding.severity == Severity.CRITICAL
def test_row_positions_ignore_non_sequential_index():
    df = pd.DataFrame(
        {"customer_id": [10, 20, 10, 30, 20]},
        index=[100, 300, 500, 700, 900],
    )

    finding = ColumnUniquenessRule(["customer_id"]).detect(df)[0]

    assert finding.evidence.affected_row_indices == (0, 1, 2, 4)
    assert (
        finding.evidence.details["row_reference"]
        == "zero_based_position"
    )
def test_rejects_ambiguous_dataframe_column_names():
    df = pd.DataFrame(
        [[1, 2], [3, 4]],
        columns=["Customer Type", "Customer Type"],
    )

    with pytest.raises(
        ValueError,
        match="Ambiguous column names",
    ):
        ColumnUniquenessRule(
            ["Customer Type"]
        ).detect(df)
def test_rejects_ambiguous_column_names_in_empty_dataframe():
    df = pd.DataFrame(
        columns=["Customer Type", "Customer Type"]
    )

    with pytest.raises(
        ValueError,
        match="Ambiguous column names",
    ):
        ColumnUniquenessRule(
            ["Customer Type"]
        ).detect(df)


def test_evidence_indices_not_truncated_at_exactly_20_affected_rows():
    import pandas as pd

    from datamind.detection.rules.column_uniqueness import ColumnUniquenessRule

    df = pd.DataFrame({"customer_id": ["A"] * 20 + ["B"]})

    findings = ColumnUniquenessRule(["customer_id"]).detect(df)

    assert len(findings) == 1
    evidence = findings[0].evidence
    assert len(evidence.affected_row_indices) == 20
    assert evidence.affected_row_indices_truncated is False


def test_evidence_indices_truncated_above_20_affected_rows():
    import pandas as pd

    from datamind.detection.rules.column_uniqueness import ColumnUniquenessRule

    df = pd.DataFrame({"customer_id": ["A"] * 21 + ["B"]})

    findings = ColumnUniquenessRule(["customer_id"]).detect(df)

    assert len(findings) == 1
    evidence = findings[0].evidence
    assert len(evidence.affected_row_indices) == 20
    assert evidence.affected_row_indices_truncated is True


def test_sample_values_not_truncated_at_exactly_10_duplicate_values():
    import pandas as pd

    from datamind.detection.rules.column_uniqueness import ColumnUniquenessRule

    values = [value for i in range(10) for value in (f"C{i}", f"C{i}")]
    df = pd.DataFrame({"customer_id": values})

    findings = ColumnUniquenessRule(["customer_id"]).detect(df)

    assert len(findings) == 1
    evidence = findings[0].evidence
    assert len(evidence.sample_values) == 10
    assert evidence.sample_values_truncated is False


def test_sample_values_truncated_above_10_duplicate_values():
    import pandas as pd

    from datamind.detection.rules.column_uniqueness import ColumnUniquenessRule

    values = [value for i in range(11) for value in (f"C{i}", f"C{i}")]
    df = pd.DataFrame({"customer_id": values})

    findings = ColumnUniquenessRule(["customer_id"]).detect(df)

    assert len(findings) == 1
    evidence = findings[0].evidence
    assert len(evidence.sample_values) == 10
    assert evidence.sample_values_truncated is True
