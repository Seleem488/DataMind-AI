import pandas as pd

from datamind.detection.engine import DetectionEngine
from datamind.detection.models import DetectionReport, Severity
from datamind.detection.registry import RuleRegistry
from datamind.detection.rules.column_uniqueness import ColumnUniquenessRule


def test_column_uniqueness_rule_integrates_with_engine():
    df = pd.DataFrame({
        "customer_id": [101, 102, 102, 103],
        "email": [
            "a@example.com",
            "b@example.com",
            "b@example.com",
            "c@example.com",
        ],
        "sales": [100, 200, 250, 300],
    })

    registry = RuleRegistry()
    registry.register(ColumnUniquenessRule(["customer_id", "email"]))

    report = DetectionEngine(registry).run(df)

    assert isinstance(report, DetectionReport)
    assert report.row_count == 4
    assert report.column_count == 3
    assert report.finding_count == 2
    assert report.executed_rules == ("column_uniqueness",)

    customer_finding, email_finding = report.findings

    for finding in report.findings:
        assert finding.rule_id == "column_uniqueness"
        assert finding.severity == Severity.HIGH
        assert finding.affected_rows == 2
        assert finding.evidence.statistics["duplicate_value_count"] == 1
        assert finding.evidence.statistics["duplicate_count"] == 1
        assert finding.evidence.affected_row_indices == (1, 2)
        assert finding.recommendation.requires_approval is True

    assert customer_finding.column == "customer_id"
    assert email_finding.column == "email"
