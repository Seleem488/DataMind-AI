import pandas as pd
import pytest

from datamind.detection.models import Severity
from datamind.detection.rules.duplicate_rows import DuplicateRowsRule


def test_detects_exact_duplicate_rows():
    df = pd.DataFrame({
        "order_id": [1, 2, 2, 3],
        "product": ["A", "B", "B", "C"],
        "sales": [100, 200, 200, 300],
    })

    findings = DuplicateRowsRule().detect(df)

    assert len(findings) == 1
    assert findings[0].rule_id == "duplicate_rows"
    assert findings[0].affected_rows == 1
    assert findings[0].severity == Severity.HIGH


def test_returns_no_findings_without_duplicates():
    df = pd.DataFrame({
        "order_id": [1, 2, 3],
        "sales": [100, 200, 300],
    })

    assert DuplicateRowsRule().detect(df) == []


def test_detects_duplicates_using_subset():
    df = pd.DataFrame({
        "customer_id": [1, 1, 2, 3],
        "product": ["A", "B", "C", "D"],
    })

    findings = DuplicateRowsRule(
        subset=["customer_id"]
    ).detect(df)

    assert len(findings) == 1
    assert findings[0].affected_rows == 1
    assert findings[0].evidence.statistics["duplicate_group_count"] == 1


def test_counts_duplicate_rows_correctly():
    df = pd.DataFrame({
        "value": ["A", "A", "A", "B", "B"],
    })

    findings = DuplicateRowsRule().detect(df)

    assert findings[0].affected_rows == 3
    assert findings[0].evidence.statistics["duplicate_group_count"] == 2
    assert findings[0].evidence.statistics["duplicate_record_count"] == 5


def test_evidence_contains_all_duplicate_row_positions():
    df = pd.DataFrame({
        "value": ["A", "B", "A", "C", "B"],
    })

    findings = DuplicateRowsRule().detect(df)

    assert findings[0].evidence.affected_row_indices == (0, 1, 2, 4)


def test_rule_does_not_modify_original_dataframe():
    df = pd.DataFrame({
        "value": ["A", "A", "B"],
    })
    original = df.copy(deep=True)

    DuplicateRowsRule().detect(df)

    pd.testing.assert_frame_equal(df, original)


def test_rejects_invalid_input():
    with pytest.raises(TypeError):
        DuplicateRowsRule().detect([1, 2, 3])


def test_rejects_empty_subset():
    with pytest.raises(ValueError):
        DuplicateRowsRule(subset=[])


def test_rejects_missing_subset_column():
    df = pd.DataFrame({"sales": [100, 100]})

    with pytest.raises(ValueError):
        DuplicateRowsRule(subset=["missing_column"]).detect(df)


def test_handles_empty_dataframe():
    df = pd.DataFrame({"value": []})

    assert DuplicateRowsRule().detect(df) == []


def test_handles_non_numeric_dataframe_index():
    df = pd.DataFrame(
        {"value": ["A", "A"]},
        index=["first", "second"],
    )

    findings = DuplicateRowsRule().detect(df)

    assert findings[0].affected_rows == 1
    assert findings[0].evidence.affected_row_indices == (0, 1)
def test_row_positions_ignore_non_sequential_index():
    df = pd.DataFrame(
        {"value": ["A", "B", "A", "C", "B"]},
        index=[100, 300, 500, 700, 900],
    )

    finding = DuplicateRowsRule().detect(df)[0]

    assert finding.evidence.affected_row_indices == (0, 1, 2, 4)
    assert (
        finding.evidence.details["row_reference"]
        == "zero_based_position"
    )

def test_evidence_indices_not_truncated_at_exactly_20_duplicate_records():
    import pandas as pd

    from datamind.detection.rules.duplicate_rows import DuplicateRowsRule

    df = pd.DataFrame({"value": ["A"] * 20 + ["B"]})

    findings = DuplicateRowsRule().detect(df)

    assert len(findings) == 1
    evidence = findings[0].evidence
    assert len(evidence.affected_row_indices) == 20
    assert evidence.affected_row_indices_truncated is False
    assert evidence.statistics["duplicate_record_count"] == 20


def test_evidence_indices_truncated_above_20_duplicate_records():
    import pandas as pd

    from datamind.detection.rules.duplicate_rows import DuplicateRowsRule

    df = pd.DataFrame({"value": ["A"] * 21 + ["B"]})

    findings = DuplicateRowsRule().detect(df)

    assert len(findings) == 1
    evidence = findings[0].evidence
    assert len(evidence.affected_row_indices) == 20
    assert evidence.affected_row_indices_truncated is True
    assert evidence.statistics["duplicate_record_count"] == 21
