"""Detection rule for duplicate rows in DataFrames."""

import pandas as pd

from ..models import Evidence, Finding, Recommendation, Severity


class DuplicateRowsRule:
    """Detect exact or subset-based duplicate rows."""

    rule_id = "duplicate_rows"

    def __init__(self, subset: list[str] | None = None) -> None:
        if subset is not None and not subset:
            raise ValueError("subset must contain at least one column.")

        self.subset = list(subset) if subset is not None else None

    def detect(self, df: pd.DataFrame) -> list[Finding]:
        if not isinstance(df, pd.DataFrame):
            raise TypeError(
                "DuplicateRowsRule expects a pandas DataFrame."
            )

        if self.subset is not None:
            missing_columns = [
                column for column in self.subset
                if column not in df.columns
            ]

            if missing_columns:
                raise ValueError(
                    f"Subset columns not found: {missing_columns}"
                )

        if df.empty:
            return []

        duplicate_mask = df.duplicated(
            subset=self.subset,
            keep="first",
        )
        duplicate_count = int(duplicate_mask.sum())

        if duplicate_count == 0:
            return []

        all_duplicate_mask = df.duplicated(
            subset=self.subset,
            keep=False,
        )

        comparison_columns = (
            self.subset
            if self.subset is not None
            else df.columns.tolist()
        )

        duplicate_group_count = len(
            df.loc[duplicate_mask, comparison_columns].drop_duplicates()
        )

        total_rows = len(df)
        duplicate_record_count = int(all_duplicate_mask.sum())
        duplicate_percentage = duplicate_count / total_rows * 100

        if duplicate_percentage <= 1:
            severity = Severity.LOW
        elif duplicate_percentage <= 5:
            severity = Severity.MEDIUM
        elif duplicate_percentage <= 50:
            severity = Severity.HIGH
        else:
            severity = Severity.CRITICAL

        affected_positions = tuple(
            int(position)
            for position, is_duplicate in enumerate(
                all_duplicate_mask.to_numpy()
            )
            if is_duplicate
        )

        return [
            Finding(
                rule_id=self.rule_id,
                severity=severity,
                title="Duplicate rows detected",
                description=(
                    f"Detected {duplicate_count} duplicate rows "
                    f"across {duplicate_group_count} duplicate groups "
                    f"({duplicate_percentage:.2f}% of all rows)."
                ),
                affected_rows=duplicate_count,
                evidence=Evidence(
                    affected_row_indices=affected_positions[:20],
                    affected_row_indices_truncated=(
                        duplicate_record_count > 20
                    ),
                    statistics={
                        "duplicate_count": duplicate_count,
                        "duplicate_group_count": duplicate_group_count,
                        "duplicate_record_count": duplicate_record_count,
                        "total_rows": total_rows,
                        "duplicate_percentage": round(
                            duplicate_percentage, 2
                        ),
                    },
                    details={
                        "detection_mode": (
                            "subset" if self.subset is not None else "exact"
                        ),
                        "subset": self.subset,
                        "keep": "first",
                        "row_reference": "zero_based_position",
                    },
                ),
                recommendation=Recommendation(
                    action="Review duplicate records before any removal.",
                    rationale=(
                        "Duplicate-looking records may represent legitimate "
                        "business events. Verify their meaning before "
                        "approving any cleaning operation."
                    ),
                ),
            )
        ]
