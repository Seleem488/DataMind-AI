import pandas as pd

from datamind.detection.engine import DetectionEngine
from datamind.detection.registry import RuleRegistry
from datamind.detection.rules.missing_values import MissingValuesRule
from datamind.detection.models import DetectionReport, Severity


def test_missing_values_rule_integrates_with_engine():
    df = pd.DataFrame({
        "sales": [100, None, 300, None],
        "profit": [10, 20, 30, 40],
    })

    registry = RuleRegistry()
    registry.register(MissingValuesRule())

    report = DetectionEngine(registry).run(df)

    assert isinstance(report, DetectionReport)
    assert report.row_count == 4
    assert report.column_count == 2
    assert report.finding_count == 1
    assert report.executed_rules == ("missing_values",)

    finding = report.findings[0]

    assert finding.rule_id == "missing_values"
    assert finding.column == "sales"
    assert finding.severity == Severity.HIGH
    assert finding.affected_rows == 2
