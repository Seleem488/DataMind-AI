
"""Detection rule for whitespace-only string values."""

import pandas as pd

from ..models import Evidence, Finding, Recommendation, Severity


class WhitespaceOnlyValuesRule:
    """Detect strings containing whitespace characters only."""

    rule_id = "whitespace_only_values"

    def detect(self, df: pd.DataFrame) -> list[Finding]:
        if not isinstance(df, pd.DataFrame):
            raise TypeError(
                "WhitespaceOnlyValuesRule expects a pandas DataFrame."
            )

        findings = []
        total_rows = len(df)

        if total_rows == 0 or len(df.columns) == 0:
            return findings

        for position in range(len(df.columns)):
            column = str(df.columns[position])
            series = df.iloc[:, position]

            whitespace_mask = series.map(
                lambda value: (
                    isinstance(value, str)
                    and value != ""
                    and value.strip() == ""
                )
            )

            affected_count = int(whitespace_mask.sum())

            if affected_count == 0:
                continue

            percentage = affected_count / total_rows * 100

            if percentage <= 5:
                severity = Severity.LOW
            elif percentage <= 20:
                severity = Severity.MEDIUM
            elif percentage <= 50:
                severity = Severity.HIGH
            else:
                severity = Severity.CRITICAL

            affected_positions = whitespace_mask.to_numpy().nonzero()[0]
            sample_values = series.iloc[
                affected_positions[:10]
            ].tolist()

            findings.append(
                Finding(
                    rule_id=self.rule_id,
                    severity=severity,
                    title=f"Whitespace-only values detected in '{column}'",
                    description=(
                        f"Column '{column}' at position {position} "
                        f"contains {affected_count} whitespace-only "
                        f"values ({percentage:.2f}%)."
                    ),
                    affected_rows=affected_count,
                    column=column,
                    evidence=Evidence(
                        affected_row_indices=tuple(
                            int(index)
                            for index in affected_positions[:20]
                        ),
                        sample_values=tuple(sample_values),
                        affected_row_indices_truncated=(
                            affected_count > 20
                        ),
                        sample_values_truncated=(
                            affected_count > 10
                        ),
                        statistics={
                            "whitespace_only_count": affected_count,
                            "total_rows": total_rows,
                            "whitespace_only_percentage": round(
                                percentage, 2
                            ),
                        },
                        details={
                            "column": column,
                            "column_position": position,
                            "detection_mode": "string_whitespace_only",
                            "empty_strings_ignored": True,
                            "missing_values_ignored": True,
                            "row_reference": "zero_based_position",
                        },
                    ),
                    recommendation=Recommendation(
                        action=(
                            f"Review and trim whitespace-only values "
                            f"in column '{column}'."
                        ),
                        rationale=(
                            "Whitespace-only values can behave like "
                            "empty data while escaping ordinary "
                            "missing-value checks. Review before "
                            "approving any cleaning operation."
                        ),
                    ),
                )
            )

        return findings
