
"""Detection rule for missing values in DataFrames."""

import pandas as pd

from ..models import Evidence, Finding, Recommendation, Severity


class MissingValuesRule:
    """Detect missing values across DataFrame columns."""

    rule_id = "missing_values"

    def detect(self, df: pd.DataFrame) -> list[Finding]:
        if not isinstance(df, pd.DataFrame):
            raise TypeError("MissingValuesRule expects a pandas DataFrame.")

        findings = []
        row_count = len(df)

        for position in range(len(df.columns)):
            column = str(df.columns[position])
            series = df.iloc[:, position]

            missing_mask = series.isna()
            missing_count = int(missing_mask.sum())

            if missing_count == 0:
                continue

            percentage = (
                missing_count / row_count * 100
                if row_count > 0 else 0.0
            )

            if percentage <= 5:
                severity = Severity.LOW
            elif percentage <= 20:
                severity = Severity.MEDIUM
            elif percentage <= 50:
                severity = Severity.HIGH
            else:
                severity = Severity.CRITICAL

            findings.append(
                Finding(
                    rule_id=self.rule_id,
                    severity=severity,
                    title=f"Missing values detected in '{column}'",
                    description=(
                        f"Column '{column}' at position {position} "
                        f"contains {missing_count} missing values "
                        f"({percentage:.2f}%)."
                    ),
                    affected_rows=missing_count,
                    column=column,
                    evidence=Evidence(
                        affected_row_indices=tuple(
                            int(i)
                            for i in missing_mask.to_numpy().nonzero()[0][:20]
                        ),
                        affected_row_indices_truncated=missing_count > 20,
                        statistics={
                            "missing_count": missing_count,
                            "total_rows": row_count,
                            "missing_percentage": round(percentage, 2),
                        },
                        details={
                            "column": column,
                            "column_position": position,
                            "row_reference": "zero_based_position",
                        },
                    ),
                    recommendation=Recommendation(
                        action="Investigate and handle missing values.",
                        rationale=(
                            "Determine why values are missing before "
                            "choosing an imputation or removal strategy."
                        ),
                    ),
                )
            )

        return findings
