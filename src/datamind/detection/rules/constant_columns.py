
"""Detection rule for constant columns in DataFrames."""

import pandas as pd

from ..._value_utils import make_hashable
from ..models import Evidence, Finding, Recommendation, Severity


class ConstantColumnsRule:
    """Detect columns containing one distinct non-null value."""

    rule_id = "constant_columns"

    def detect(self, df: pd.DataFrame) -> list[Finding]:
        """Detect constant columns without modifying the DataFrame."""

        if not isinstance(df, pd.DataFrame):
            raise TypeError(
                "ConstantColumnsRule expects a pandas DataFrame."
            )

        if len(df) <= 1 or len(df.columns) == 0:
            return []

        total_rows = len(df)
        total_columns = len(df.columns)
        constant_columns = []

        for position in range(total_columns):
            series = df.iloc[:, position]
            non_null = series.dropna()

            if non_null.empty:
                continue

            unique_values = {
                make_hashable(value)
                for value in non_null.tolist()
            }
            unique_count = len(unique_values)

            if unique_count == 1:
                constant_columns.append(
                    (
                        position,
                        str(df.columns[position]),
                        non_null.iloc[0],
                        len(non_null),
                    )
                )

        if not constant_columns:
            return []

        affected_column_count = len(constant_columns)
        affected_percentage = (
            affected_column_count / total_columns * 100
        )

        if affected_percentage <= 5:
            severity = Severity.LOW
        elif affected_percentage <= 20:
            severity = Severity.MEDIUM
        elif affected_percentage <= 50:
            severity = Severity.HIGH
        else:
            severity = Severity.CRITICAL

        findings = []

        for position, column, constant_value, non_null_count in constant_columns:
            missing_count = total_rows - non_null_count

            findings.append(
                Finding(
                    rule_id=self.rule_id,
                    severity=severity,
                    title=f"Constant column detected: '{column}'",
                    description=(
                        f"Column '{column}' at position {position} "
                        f"contains only one distinct non-null value "
                        f"across {non_null_count} rows. "
                        f"It has {missing_count} missing values."
                    ),
                    affected_rows=total_rows,
                    column=column,
                    evidence=Evidence(
                        sample_values=(constant_value,),
                        statistics={
                            "unique_value_count": 1,
                            "constant_value_count": non_null_count,
                            "missing_count": missing_count,
                            "total_rows": total_rows,
                            "affected_column_count": affected_column_count,
                            "total_columns": total_columns,
                            "affected_percentage": round(
                                affected_percentage, 2
                            ),
                        },
                        details={
                            "column": column,
                            "column_position": position,
                            "detection_mode": "automatic",
                            "null_values_ignored": True,
                            "all_null_columns_ignored": True,
                            "row_reference": "zero_based_position",
                        },
                    ),
                    recommendation=Recommendation(
                        action=(
                            f"Review whether column '{column}' "
                            "should be retained."
                        ),
                        rationale=(
                            "A constant column may provide limited "
                            "analytical value, but it can still carry "
                            "business meaning. Review before approving "
                            "any removal."
                        ),
                    ),
                )
            )

        return findings
