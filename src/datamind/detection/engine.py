"""Execution engine for data quality detection rules."""

import pandas as pd

from .models import DetectionReport, Finding
from .registry import RuleRegistry


class DetectionEngine:
    """Run registered detection rules against a DataFrame."""

    def __init__(self, registry: RuleRegistry | None = None) -> None:
        self.registry = registry if registry is not None else RuleRegistry()

    def run(self, df: pd.DataFrame) -> DetectionReport:
        """Execute all registered rules and return a detection report.

        Each rule receives its own deep copy to protect the original
        DataFrame from accidental modifications by detection rules.
        """

        if not isinstance(df, pd.DataFrame):
            raise TypeError("DetectionEngine expects a pandas DataFrame.")

        findings: list[Finding] = []
        executed_rules: list[str] = []

        for rule in self.registry:
            rule_input = df.copy(deep=True)
            rule_findings = rule.detect(rule_input)

            if not isinstance(rule_findings, list):
                raise TypeError(
                    f"Rule '{rule.rule_id}' must return a list of Finding objects."
                )

            for finding in rule_findings:
                if not isinstance(finding, Finding):
                    raise TypeError(
                        f"Rule '{rule.rule_id}' returned an invalid finding."
                    )

                if finding.rule_id != rule.rule_id:
                    raise ValueError(
                        f"Finding rule_id '{finding.rule_id}' does not match "
                        f"executing rule '{rule.rule_id}'."
                    )

                findings.append(finding)

            executed_rules.append(rule.rule_id)

        return DetectionReport(
            row_count=len(df),
            column_count=len(df.columns),
            findings=tuple(findings),
            executed_rules=tuple(executed_rules),
        )
