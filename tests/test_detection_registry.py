import pytest

from datamind.detection.models import Finding
from datamind.detection.registry import RuleRegistry


class DummyRule:
    rule_id = "dummy_rule"

    def detect(self, df):
        return []


def test_register_rule():
    registry = RuleRegistry()
    rule = DummyRule()

    registry.register(rule)

    assert len(registry) == 1
    assert registry.contains("dummy_rule")
    assert registry.get("dummy_rule") is rule


def test_duplicate_registration():
    registry = RuleRegistry()

    registry.register(DummyRule())

    with pytest.raises(ValueError):
        registry.register(DummyRule())


def test_invalid_rule():
    registry = RuleRegistry()

    with pytest.raises(ValueError):
        registry.register(object())


def test_rule_without_detect_method():
    class InvalidRule:
        rule_id = "invalid"

    registry = RuleRegistry()

    with pytest.raises(TypeError):
        registry.register(InvalidRule())


def test_get_all_preserves_registration_order():
    registry = RuleRegistry()

    first = DummyRule()

    class SecondRule:
        rule_id = "second_rule"

        def detect(self, df):
            return []

    second = SecondRule()

    registry.register(first)
    registry.register(second)

    assert registry.get_all() == (first, second)


def test_unregister_rule():
    registry = RuleRegistry()
    rule = DummyRule()

    registry.register(rule)

    removed = registry.unregister("dummy_rule")

    assert removed is rule
    assert len(registry) == 0
    assert not registry.contains("dummy_rule")


def test_get_unregistered_rule():
    registry = RuleRegistry()

    with pytest.raises(KeyError):
        registry.get("missing_rule")
