
import pandas as pd

from datamind.detection.engine import DetectionEngine
from datamind.detection.registry import RuleRegistry
from datamind.detection.rules.constant_columns import ConstantColumnsRule


def test_constant_columns_rule_integrates_with_detection_engine():
    df = pd.DataFrame({
        "Customer Type": ["Retail", "Retail", "Retail"],
        "Sales": [100, 200, 300],
    })

    registry = RuleRegistry()
    registry.register(ConstantColumnsRule())

    engine = DetectionEngine(registry)
    report = engine.run(df)

    assert report.row_count == 3
    assert report.column_count == 2
    assert report.executed_rules == ("constant_columns",)
    assert report.finding_count == 1
    assert report.findings[0].column == "Customer Type"


def test_constant_columns_rule_does_not_modify_original_data():
    df = pd.DataFrame({
        "Customer Type": ["Retail", "Retail", "Retail"],
        "Sales": [100, 200, 300],
    })

    original = df.copy(deep=True)

    registry = RuleRegistry()
    registry.register(ConstantColumnsRule())

    engine = DetectionEngine(registry)
    engine.run(df)

    pd.testing.assert_frame_equal(df, original)


def test_constant_columns_rule_works_with_other_detection_rules():
    from datamind.detection.rules.missing_values import MissingValuesRule

    df = pd.DataFrame({
        "Customer Type": ["Retail", "Retail", "Retail"],
        "Sales": [100, None, 300],
    })

    registry = RuleRegistry()
    registry.register(ConstantColumnsRule())
    registry.register(MissingValuesRule())

    engine = DetectionEngine(registry)
    report = engine.run(df)

    assert report.executed_rules == (
        "constant_columns",
        "missing_values",
    )

    assert report.finding_count == 2

    rule_ids = {finding.rule_id for finding in report.findings}

    assert rule_ids == {
        "constant_columns",
        "missing_values",
    }
