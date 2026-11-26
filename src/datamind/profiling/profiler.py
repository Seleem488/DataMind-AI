"""Dataset profiling utilities."""

from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import pandas as pd


@dataclass(frozen=True)
class ColumnProfile:
    column_name: str
    dtype: str
    non_null_count: int
    missing_count: int
    missing_pct: float
    unique_count: int
    unique_pct: float


@dataclass(frozen=True)
class DatasetProfile:
    row_count: int
    column_count: int
    duplicate_row_count: int
    memory_usage_bytes: int
    columns: list[ColumnProfile]

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-compatible dictionary."""
        return asdict(self)


def profile_dataframe(df: pd.DataFrame) -> DatasetProfile:
    """Generate a non-destructive profile of a pandas DataFrame."""

    if not isinstance(df, pd.DataFrame):
        raise TypeError("Expected a pandas DataFrame.")

    row_count, column_count = df.shape
    column_profiles = []

    for index, name in enumerate(df.columns):
        series = df.iloc[:, index]

        missing_count = int(series.isna().sum())
        non_null_count = row_count - missing_count
        unique_count = int(series.nunique(dropna=True))

        missing_pct = (
            missing_count / row_count * 100
            if row_count else 0.0
        )

        unique_pct = (
            unique_count / non_null_count * 100
            if non_null_count else 0.0
        )

        column_profiles.append(
            ColumnProfile(
                column_name=str(name),
                dtype=str(series.dtype),
                non_null_count=non_null_count,
                missing_count=missing_count,
                missing_pct=round(missing_pct, 2),
                unique_count=unique_count,
                unique_pct=round(unique_pct, 2),
            )
        )

    return DatasetProfile(
        row_count=row_count,
        column_count=column_count,
        duplicate_row_count=int(df.duplicated().sum()),
        memory_usage_bytes=int(
            df.memory_usage(index=True, deep=True).sum()
        ),
        columns=column_profiles,
    )


def profile_csv(
    path: str | Path,
    **read_csv_kwargs: Any,
) -> DatasetProfile:
    """Load and profile a CSV file without modifying the source."""

    csv_path = Path(path)

    if not csv_path.is_file():
        raise FileNotFoundError(f"CSV file not found: {csv_path}")

    df = pd.read_csv(csv_path, **read_csv_kwargs)

    return profile_dataframe(df)



def profile_excel(
    path: str | Path,
    sheet_name: str | int = 0,
    engine: str = "calamine",
    **read_excel_kwargs: Any,
) -> DatasetProfile:
    """Load and profile an Excel sheet without modifying the source."""

    excel_path = Path(path)

    if not excel_path.is_file():
        raise FileNotFoundError(
            f"Excel file not found: {excel_path}"
        )

    if excel_path.suffix.lower() not in {".xls", ".xlsx"}:
        raise ValueError(
            "Unsupported Excel format. Expected .xls or .xlsx."
        )

    df = pd.read_excel(
        excel_path,
        sheet_name=sheet_name,
        engine=engine,
        **read_excel_kwargs,
    )

    if not isinstance(df, pd.DataFrame):
        raise TypeError(
            "Expected sheet_name to select a single Excel sheet."
        )

    return profile_dataframe(df)
