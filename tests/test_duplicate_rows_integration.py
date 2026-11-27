import pandas as pd

from datamind.detection.engine import DetectionEngine
from datamind.detection.models import DetectionReport, Severity
from datamind.detection.registry import RuleRegistry
from datamind.detection.rules.duplicate_rows import DuplicateRowsRule


def test_duplicate_rows_rule_integrates_with_engine():
    df = pd.DataFrame({
        "order_id": [101, 102, 102, 103],
        "product": ["A", "B", "B", "C"],
        "sales": [100, 200, 200, 300],
    })

    registry = RuleRegistry()
    registry.register(DuplicateRowsRule())

    report = DetectionEngine(registry).run(df)

    assert isinstance(report, DetectionReport)
    assert report.row_count == 4
    assert report.column_count == 3
    assert report.finding_count == 1
    assert report.executed_rules == ("duplicate_rows",)

    finding = report.findings[0]

    assert finding.rule_id == "duplicate_rows"
    assert finding.severity == Severity.HIGH
    assert finding.affected_rows == 1
    assert finding.evidence.statistics["duplicate_group_count"] == 1
    assert finding.evidence.statistics["duplicate_record_count"] == 2
    assert finding.evidence.affected_row_indices == (1, 2)
    assert finding.recommendation.requires_approval is True
