"""Detection rule for uniqueness constraints on DataFrame columns."""

import pandas as pd

from ..models import Evidence, Finding, Recommendation, Severity


class ColumnUniquenessRule:
    """Detect duplicate non-null values in columns requiring uniqueness."""

    rule_id = "column_uniqueness"

    def __init__(self, columns: list[str]) -> None:
        if not isinstance(columns, list) or not columns:
            raise ValueError("columns must be a non-empty list.")

        if any(
            not isinstance(column, str) or not column.strip()
            for column in columns
        ):
            raise ValueError("All column names must be non-empty strings.")

        if len(columns) != len(set(columns)):
            raise ValueError("Duplicate column names are not allowed.")

        self.columns = list(columns)

    def detect(self, df: pd.DataFrame) -> list[Finding]:
        """Detect duplicate values without modifying the DataFrame."""

        if not isinstance(df, pd.DataFrame):
            raise TypeError(
                "ColumnUniquenessRule expects a pandas DataFrame."
            )

        ambiguous_columns = [
            column for column in self.columns
            if list(df.columns).count(column) > 1
        ]

        if ambiguous_columns:
            raise ValueError(
                "Ambiguous column names: "
                + ", ".join(
                    f"'{column}' appears more than once"
                    for column in ambiguous_columns
                )
            )

        missing_columns = [
            column for column in self.columns
            if column not in df.columns
        ]

        if missing_columns:
            raise ValueError(
                f"Columns not found: {missing_columns}"
            )

        if df.empty:
            return []

        findings = []
        total_rows = len(df)

        for column in self.columns:
            series = df[column]

            duplicate_mask = (
                series.notna() & series.duplicated(keep=False)
            )
            excess_mask = (
                series.notna() & series.duplicated(keep="first")
            )

            affected_rows = int(duplicate_mask.sum())
            duplicate_count = int(excess_mask.sum())

            if duplicate_count == 0:
                continue

            duplicate_values = (
                series.loc[duplicate_mask]
                .drop_duplicates()
                .tolist()
            )

            duplicate_value_count = len(duplicate_values)

            percentage = affected_rows / total_rows * 100

            if percentage <= 1:
                severity = Severity.LOW
            elif percentage <= 5:
                severity = Severity.MEDIUM
            elif percentage <= 50:
                severity = Severity.HIGH
            else:
                severity = Severity.CRITICAL

            affected_positions = tuple(
                int(position)
                for position, is_duplicate in enumerate(
                    duplicate_mask.to_numpy()
                )
                if is_duplicate
            )

            findings.append(
                Finding(
                    rule_id=self.rule_id,
                    severity=severity,
                    title=f"Duplicate values detected in '{column}'",
                    description=(
                        f"Column '{column}' contains "
                        f"{duplicate_value_count} duplicated values "
                        f"affecting {affected_rows} rows "
                        f"({percentage:.2f}% of all rows)."
                    ),
                    affected_rows=affected_rows,
                    column=column,
                    evidence=Evidence(
                        affected_row_indices=affected_positions[:20],
                        sample_values=tuple(duplicate_values[:10]),
                        affected_row_indices_truncated=(
                            affected_rows > 20
                        ),
                        sample_values_truncated=(
                            duplicate_value_count > 10
                        ),
                        statistics={
                            "duplicate_value_count": duplicate_value_count,
                            "duplicate_count": duplicate_count,
                            "affected_rows": affected_rows,
                            "total_rows": total_rows,
                            "affected_percentage": round(percentage, 2),
                        },
                        details={
                            "column": column,
                            "detection_mode": "column_uniqueness",
                            "null_values_ignored": True,
                            "row_reference": "zero_based_position",
                        },
                    ),
                    recommendation=Recommendation(
                        action=(
                            f"Review duplicate values in '{column}' "
                            "before any removal or modification."
                        ),
                        rationale=(
                            "This column has an explicitly configured "
                            "uniqueness constraint. Verify whether repeated "
                            "values violate the intended business rules "
                            "before approving any cleaning operation."
                        ),
                    ),
                )
            )

        return findings
