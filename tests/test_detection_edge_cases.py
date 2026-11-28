
import pandas as pd
import pytest

from datamind.detection.rules.column_uniqueness import ColumnUniquenessRule
from datamind.detection.rules.duplicate_rows import DuplicateRowsRule
from datamind.detection.rules.constant_columns import ConstantColumnsRule


def test_uniqueness_rejects_missing_column_in_empty_dataframe():
    with pytest.raises(ValueError, match="Columns not found"):
        ColumnUniquenessRule(["customer_id"]).detect(pd.DataFrame())


def test_duplicate_rows_rejects_missing_subset_in_empty_dataframe():
    with pytest.raises(ValueError, match="Subset columns not found"):
        DuplicateRowsRule(["customer_id"]).detect(pd.DataFrame())


def test_constant_columns_detects_repeated_dictionary_values():
    df = pd.DataFrame({
        "metadata": [
            {"source": "api", "version": 1},
            {"source": "api", "version": 1},
        ]
    })

    findings = ConstantColumnsRule().detect(df)

    assert len(findings) == 1
    assert findings[0].column == "metadata"
    assert findings[0].evidence.statistics["unique_value_count"] == 1


def test_constant_columns_detects_repeated_nested_list_values():
    df = pd.DataFrame({
        "metadata": [
            {"tags": ["AI", "ML"]},
            {"tags": ["AI", "ML"]},
        ]
    })

    findings = ConstantColumnsRule().detect(df)

    assert len(findings) == 1
    assert findings[0].evidence.statistics["unique_value_count"] == 1


def test_constant_columns_distinguishes_different_nested_values():
    df = pd.DataFrame({
        "metadata": [
            {"tags": ["AI", "ML"]},
            {"tags": ["AI", "Data"]},
        ]
    })

    assert ConstantColumnsRule().detect(df) == []


def test_constant_columns_ignores_missing_values_with_dictionaries():
    df = pd.DataFrame({
        "metadata": [
            {"source": "api"},
            None,
            {"source": "api"},
        ]
    })

    findings = ConstantColumnsRule().detect(df)

    assert len(findings) == 1
    assert findings[0].evidence.statistics["unique_value_count"] == 1
    assert findings[0].evidence.statistics["missing_count"] == 1


def test_duplicate_rows_handles_dictionary_values():
    df = pd.DataFrame({
        "metadata": [
            {"a": 1},
            {"a": 1},
        ]
    })

    findings = DuplicateRowsRule().detect(df)

    assert len(findings) == 1
    assert findings[0].affected_rows == 1


def test_column_uniqueness_handles_list_values():
    df = pd.DataFrame({
        "metadata": [
            ["AI"],
            ["AI"],
        ]
    })

    findings = ColumnUniquenessRule(["metadata"]).detect(df)

    assert len(findings) == 1
    assert findings[0].affected_rows == 2
