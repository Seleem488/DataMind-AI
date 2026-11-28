import pandas as pd
import pytest

from datamind.detection.engine import DetectionEngine
from datamind.detection.models import (
    DetectionReport,
    Evidence,
    Finding,
    Recommendation,
    Severity,
)
from datamind.detection.registry import RuleRegistry


class DummyRule:
    rule_id = "dummy_rule"

    def detect(self, df):
        return []


class MutatingRule:
    rule_id = "mutating_rule"

    def detect(self, df):
        df.loc[0, "sales"] = 999
        return []


class InvalidReturnRule:
    rule_id = "invalid_return"

    def detect(self, df):
        return "not a list"


class InvalidFindingRule:
    rule_id = "invalid_finding"

    def detect(self, df):
        return ["not a Finding"]


class MismatchedFindingRule:
    rule_id = "mismatched_rule"

    def detect(self, df):
        return [
            Finding(
                rule_id="another_rule",
                severity=Severity.LOW,
                title="Test",
                description="Test finding",
                affected_rows=1,
                evidence=Evidence(),
                recommendation=Recommendation(
                    action="Investigate",
                    rationale="Testing rule validation.",
                ),
            )
        ]


def test_engine_returns_detection_report():
    df = pd.DataFrame({"sales": [100, 200]})

    registry = RuleRegistry()
    registry.register(DummyRule())

    report = DetectionEngine(registry).run(df)

    assert isinstance(report, DetectionReport)
    assert report.row_count == 2
    assert report.column_count == 1
    assert report.finding_count == 0
    assert report.executed_rules == ("dummy_rule",)


def test_engine_with_empty_registry():
    df = pd.DataFrame({"sales": [100, 200]})

    report = DetectionEngine().run(df)

    assert report.row_count == 2
    assert report.column_count == 1
    assert report.finding_count == 0
    assert report.executed_rules == ()


def test_engine_rejects_invalid_input():
    with pytest.raises(TypeError):
        DetectionEngine().run([1, 2, 3])


def test_detection_does_not_modify_original_dataframe():
    df = pd.DataFrame({"sales": [100, 200]})
    original = df.copy(deep=True)

    registry = RuleRegistry()
    registry.register(MutatingRule())

    DetectionEngine(registry).run(df)

    pd.testing.assert_frame_equal(df, original)


def test_engine_rejects_non_list_rule_output():
    registry = RuleRegistry()
    registry.register(InvalidReturnRule())

    with pytest.raises(TypeError):
        DetectionEngine(registry).run(pd.DataFrame({"sales": [100]}))


def test_engine_rejects_invalid_finding():
    registry = RuleRegistry()
    registry.register(InvalidFindingRule())

    with pytest.raises(TypeError):
        DetectionEngine(registry).run(pd.DataFrame({"sales": [100]}))


def test_engine_rejects_mismatched_rule_id():
    registry = RuleRegistry()
    registry.register(MismatchedFindingRule())

    with pytest.raises(ValueError):
        DetectionEngine(registry).run(pd.DataFrame({"sales": [100]}))

import copy


class NestedMutatingRule:
    rule_id = "nested_mutating_rule"

    def detect(self, df):
        df.at[0, "metadata"]["tags"].append("corrupted")
        df.at[0, "metadata"]["details"]["score"] = 999
        return []


class NestedVerificationRule:
    rule_id = "nested_verification_rule"

    def detect(self, df):
        assert df.at[0, "metadata"] == {
            "tags": ["original"],
            "details": {"score": 10},
        }
        return []


def test_detection_protects_nested_mutable_objects():
    df = pd.DataFrame(
        {
            "metadata": [
                {
                    "tags": ["original"],
                    "details": {"score": 10},
                }
            ]
        }
    )

    original = copy.deepcopy(df)

    registry = RuleRegistry()
    registry.register(NestedMutatingRule())

    DetectionEngine(registry).run(df)

    assert df.at[0, "metadata"] == original.at[0, "metadata"]


def test_each_rule_receives_independent_nested_objects():
    df = pd.DataFrame(
        {
            "metadata": [
                {
                    "tags": ["original"],
                    "details": {"score": 10},
                }
            ]
        }
    )

    registry = RuleRegistry()
    registry.register(NestedMutatingRule())
    registry.register(NestedVerificationRule())

    report = DetectionEngine(registry).run(df)

    assert report.executed_rules == (
        "nested_mutating_rule",
        "nested_verification_rule",
    )

    assert df.at[0, "metadata"]["tags"] == ["original"]
    assert df.at[0, "metadata"]["details"]["score"] == 10

def test_engine_detects_rule_identity_change_when_detection_raises():
    class IdentityChangingFailingRule:
        rule_id = "original_rule"

        def detect(self, df):
            self.rule_id = "changed_rule"
            raise RuntimeError("Detection failed")

    registry = RuleRegistry()
    registry.register(IdentityChangingFailingRule())

    engine = DetectionEngine(registry)

    with pytest.raises(
        ValueError,
        match="changed its rule_id during execution",
    ):
        engine.run(pd.DataFrame({"value": [1, 2]}))
