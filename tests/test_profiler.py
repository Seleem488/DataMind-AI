import pandas as pd
import pytest

from datamind.profiling import profile_csv, profile_dataframe


def test_basic_dataset_profile():
    df = pd.DataFrame({
        "name": ["Ali", "Mona", "Ali"],
        "age": [20, 25, 20],
    })

    result = profile_dataframe(df)

    assert result.row_count == 3
    assert result.column_count == 2
    assert result.duplicate_row_count == 1
    assert result.memory_usage_bytes > 0


def test_missing_values_detection():
    df = pd.DataFrame({
        "score": [10, None, 30, None],
    })

    result = profile_dataframe(df)
    column = result.columns[0]

    assert column.missing_count == 2
    assert column.non_null_count == 2
    assert column.missing_pct == 50.0


def test_unique_values_detection():
    df = pd.DataFrame({
        "category": ["A", "B", "A", None],
    })

    result = profile_dataframe(df)
    column = result.columns[0]

    assert column.unique_count == 2
    assert column.unique_pct == 66.67


def test_empty_dataframe():
    df = pd.DataFrame(columns=["name", "age"])

    result = profile_dataframe(df)

    assert result.row_count == 0
    assert result.column_count == 2
    assert result.duplicate_row_count == 0


def test_invalid_input():
    with pytest.raises(TypeError):
        profile_dataframe(["not", "a", "dataframe"])


def test_profile_csv(tmp_path):
    csv_path = tmp_path / "sample.csv"
    csv_path.write_text(
        "name,age\nAli,20\nMona,25\n",
        encoding="utf-8",
    )

    result = profile_csv(csv_path)

    assert result.row_count == 2
    assert result.column_count == 2


def test_missing_csv_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        profile_csv(tmp_path / "missing.csv")



def test_profile_excel(tmp_path):
    from datamind.profiling import profile_excel

    excel_path = tmp_path / "sample.xlsx"

    with pd.ExcelWriter(excel_path, engine="openpyxl") as writer:
        pd.DataFrame({
            "name": ["Ali", "Mona"],
            "age": [20, 25],
        }).to_excel(writer, sheet_name="Orders", index=False)

        pd.DataFrame({
            "region": ["East", "West"],
        }).to_excel(writer, sheet_name="People", index=False)

    result = profile_excel(excel_path, sheet_name="Orders")

    assert result.row_count == 2
    assert result.column_count == 2


def test_profile_excel_missing_file(tmp_path):
    from datamind.profiling import profile_excel

    with pytest.raises(FileNotFoundError):
        profile_excel(tmp_path / "missing.xlsx")


def test_profile_excel_invalid_extension(tmp_path):
    from datamind.profiling import profile_excel

    path = tmp_path / "sample.csv"
    path.write_text("name\nAli\n", encoding="utf-8")

    with pytest.raises(ValueError):
        profile_excel(path)
from pathlib import Path

import pytest

from datamind.profiling import profile_excel


def test_profile_real_superstore_xls():
    project_root = Path(__file__).resolve().parents[1]
    xls_path = project_root / "data" / "raw" / "sample_-_superstore.xls"

    if not xls_path.exists():
        pytest.skip("Local Superstore XLS dataset is unavailable.")

    result = profile_excel(
        xls_path,
        sheet_name="Orders",
        engine="calamine",
    )

    assert result.row_count == 10194
    assert result.column_count == 21
    assert result.duplicate_row_count == 0
