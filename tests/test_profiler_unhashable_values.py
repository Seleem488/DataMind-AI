import numpy as np
import pandas as pd
import pytest

from datamind.profiling import profile_dataframe


def test_profiles_nested_dictionaries():
    df = pd.DataFrame({
        "metadata": [
            {"tags": ["AI", "Data"], "details": {"level": 1}},
            {"tags": ["AI", "Data"], "details": {"level": 1}},
            {"tags": ["ML"], "details": {"level": 2}},
            None,
        ]
    })

    result = profile_dataframe(df)
    column = result.columns[0]

    assert column.unique_count == 2
    assert column.missing_count == 1
    assert column.non_null_count == 3
    assert column.unique_pct == 66.67
    assert result.duplicate_row_count == 1


def test_profiles_lists_and_nested_values():
    df = pd.DataFrame({
        "items": [
            ["AI", {"score": 10}],
            ["AI", {"score": 10}],
            ["ML", {"score": 20}],
        ]
    })

    result = profile_dataframe(df)

    assert result.columns[0].unique_count == 2
    assert result.duplicate_row_count == 1


def test_profiles_numpy_arrays():
    df = pd.DataFrame({
        "vector": [
            np.array([1, 2, 3]),
            np.array([1, 2, 3]),
            np.array([4, 5, 6]),
        ]
    })

    result = profile_dataframe(df)

    assert result.columns[0].unique_count == 2
    assert result.duplicate_row_count == 1


def test_profiles_sets_and_frozensets():
    df = pd.DataFrame({
        "values": [
            {"AI", "Data"},
            {"Data", "AI"},
            {"ML"},
        ]
    })

    result = profile_dataframe(df)

    assert result.columns[0].unique_count == 2
    assert result.duplicate_row_count == 1


def test_normalizes_missing_values_inside_nested_objects():
    df = pd.DataFrame({
        "metadata": [
            {"value": None, "tags": ["AI"]},
            {"tags": ["AI"], "value": pd.NA},
            {"value": 10, "tags": ["ML"]},
        ]
    })

    result = profile_dataframe(df)

    assert result.columns[0].unique_count == 2
    assert result.duplicate_row_count == 1


def test_duplicate_rows_with_nested_dictionaries():
    df = pd.DataFrame({
        "metadata": [
            {"user": {"id": 1, "roles": ["admin"]}},
            {"user": {"id": 1, "roles": ["admin"]}},
            {"user": {"id": 2, "roles": ["user"]}},
        ],
        "score": [90, 90, 80],
    })

    result = profile_dataframe(df)

    assert result.duplicate_row_count == 1


def test_profiling_does_not_modify_original_dataframe():
    df = pd.DataFrame({
        "metadata": [
            {"tags": ["AI", "Data"]},
            {"tags": ["ML"]},
        ]
    })

    original = df.copy(deep=True)

    profile_dataframe(df)

    pd.testing.assert_frame_equal(df, original)


def test_mixed_hashable_and_unhashable_values():
    df = pd.DataFrame({
        "value": [
            "AI",
            "AI",
            ["Data"],
            ["Data"],
            {"category": "ML"},
        ]
    })

    result = profile_dataframe(df)

    assert result.columns[0].unique_count == 3
    assert result.duplicate_row_count == 2


def test_empty_dataframe_with_unhashable_column():
    df = pd.DataFrame({
        "metadata": pd.Series(dtype=object)
    })

    result = profile_dataframe(df)

    assert result.row_count == 0
    assert result.columns[0].unique_count == 0
    assert result.duplicate_row_count == 0

def test_profiles_tuples_with_equivalent_missing_values():
    df = pd.DataFrame({
        "value": [
            (None,),
            (float("nan"),),
            (pd.NA,),
        ]
    })

    result = profile_dataframe(df)

    assert result.columns[0].unique_count == 1


def test_profiler_and_constant_rule_use_consistent_nested_semantics():
    from datamind.detection.rules.constant_columns import (
        ConstantColumnsRule,
    )

    df = pd.DataFrame({
        "value": [
            (None,),
            (float("nan"),),
            (pd.NA,),
        ]
    })

    profile = profile_dataframe(df)
    findings = ConstantColumnsRule().detect(df)

    assert profile.columns[0].unique_count == 1
    assert len(findings) == 1
    assert findings[0].evidence.statistics["unique_value_count"] == 1
