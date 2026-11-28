
"""Execution engine for data quality detection rules."""

import copy

import pandas as pd

from .models import DetectionReport, Finding
from .registry import RuleRegistry


def _copy_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Create an isolated DataFrame copy, including nested object values."""

    result = df.copy(deep=True)

    for position in range(df.shape[1]):
        if df.dtypes.iloc[position] == object:
            values = [
                copy.deepcopy(value)
                for value in df.iloc[:, position].array
            ]

            result.isetitem(
                position,
                pd.Series(values, index=df.index, dtype=object),
            )

    return result


class DetectionEngine:
    """Run registered detection rules against a DataFrame."""

    def __init__(self, registry: RuleRegistry | None = None) -> None:
        self.registry = registry if registry is not None else RuleRegistry()

    def run(self, df: pd.DataFrame) -> DetectionReport:
        """Execute rules and return an aggregated detection report.

        Each rule receives an independent DataFrame copy, including
        independent nested mutable objects in object-dtype columns.
        """

        if not isinstance(df, pd.DataFrame):
            raise TypeError("DetectionEngine expects a pandas DataFrame.")

        findings: list[Finding] = []
        executed_rules: list[str] = []

        # Validate all registered rule identities before execution.
        rules = self.registry.get_all()

        for rule in rules:
            rule_id = rule.rule_id
            rule_input = _copy_dataframe(df)

            try:
                rule_findings = rule.detect(rule_input)

            finally:
                # A rule must not change its identity during execution,
                # even when detect() raises an exception.
                if rule.rule_id != rule_id:
                    raise ValueError(
                        f"Rule '{rule_id}' changed its rule_id during execution."
                    )

            if not isinstance(rule_findings, list):
                raise TypeError(
                    f"Rule '{rule_id}' must return a list of Finding objects."
                )

            for finding in rule_findings:
                if not isinstance(finding, Finding):
                    raise TypeError(
                        f"Rule '{rule_id}' returned an invalid finding."
                    )

                if finding.rule_id != rule_id:
                    raise ValueError(
                        f"Finding rule_id '{finding.rule_id}' does not match "
                        f"executing rule '{rule_id}'."
                    )

                findings.append(finding)

            executed_rules.append(rule_id)

        return DetectionReport(
            row_count=len(df),
            column_count=len(df.columns),
            findings=tuple(findings),
            executed_rules=tuple(executed_rules),
        )
