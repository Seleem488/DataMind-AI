
import pandas as pd
import pytest

from datamind.quality import DataQualityReport, DataQualityService


def test_service_returns_unified_report():
    df = pd.DataFrame({
        "customer": ["Ali", "Mona", "Ali"],
        "age": [20, None, 20],
        "region": ["East", "East", "East"],
    })

    report = DataQualityService().analyze(df)

    assert isinstance(report, DataQualityReport)

    assert report.profile.row_count == 3
    assert report.profile.column_count == 3

    assert report.detection.row_count == 3
    assert set(report.detection.executed_rules) == {
        "missing_values",
        "whitespace_only_values",
        "duplicate_rows",
        "constant_columns",
    }


def test_service_detects_configured_unique_columns():
    df = pd.DataFrame({
        "Customer ID": ["C1", "C2", "C1"],
    })

    report = DataQualityService(
        unique_columns=["Customer ID"]
    ).analyze(df)

    assert "column_uniqueness" in report.detection.executed_rules

    assert any(
        finding.rule_id == "column_uniqueness"
        for finding in report.detection.findings
    )


def test_service_does_not_modify_original_dataframe():
    df = pd.DataFrame({
        "sales": [100, 200, 100],
    })
    original = df.copy(deep=True)

    DataQualityService().analyze(df)

    pd.testing.assert_frame_equal(df, original)


def test_service_report_to_dict():
    df = pd.DataFrame({
        "name": ["Ali", "Mona"],
    })

    report = DataQualityService().analyze(df)
    result = report.to_dict()

    assert set(result) == {"profile", "detection"}
    assert result["profile"]["row_count"] == 2
    assert result["detection"]["row_count"] == 2


def test_service_rejects_registry_and_unique_columns_together():
    from datamind.quality import build_default_registry

    with pytest.raises(ValueError):
        DataQualityService(
            registry=build_default_registry(),
            unique_columns=["Customer ID"],
        )


def test_service_rejects_invalid_input():
    with pytest.raises(TypeError):
        DataQualityService().analyze(["not", "a", "dataframe"])


def test_service_detects_whitespace_only_values():
    df = pd.DataFrame({
        "customer": ["Ali", "   ", "Mona", "\t"],
    })

    report = DataQualityService().analyze(df)

    assert "whitespace_only_values" in (
        report.detection.executed_rules
    )

    findings = [
        finding
        for finding in report.detection.findings
        if finding.rule_id == "whitespace_only_values"
    ]

    assert len(findings) == 1
    assert findings[0].column == "customer"
    assert findings[0].affected_rows == 2
    assert findings[0].evidence.affected_row_indices == (1, 3)

def test_service_uses_only_custom_registry():
    from datamind.detection.registry import RuleRegistry

    class CustomRule:
        rule_id = "custom_rule"

        def detect(self, df):
            return []

    registry = RuleRegistry()
    registry.register(CustomRule())

    report = DataQualityService(registry=registry).analyze(
        pd.DataFrame({"value": [1, 2, 3]})
    )

    assert report.detection.executed_rules == ("custom_rule",)


def test_service_preserves_nested_mutable_values():
    df = pd.DataFrame({
        "metadata": [
            {"tags": ["original"], "score": 10}
        ]
    })

    original = {
        "tags": ["original"],
        "score": 10,
    }

    class MutatingRule:
        rule_id = "mutating_rule"

        def detect(self, data):
            data.at[0, "metadata"]["tags"].append("corrupted")
            data.at[0, "metadata"]["score"] = 999
            return []

    from datamind.detection.registry import RuleRegistry

    registry = RuleRegistry()
    registry.register(MutatingRule())

    DataQualityService(registry=registry).analyze(df)

    assert df.at[0, "metadata"] == original
