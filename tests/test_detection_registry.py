
import pytest

from datamind.detection.registry import RuleRegistry


class DummyRule:
    def __init__(self, rule_id="dummy_rule"):
        self.rule_id = rule_id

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

    with pytest.raises(ValueError, match="already registered"):
        registry.register(DummyRule())


def test_invalid_rule():
    registry = RuleRegistry()

    with pytest.raises(ValueError):
        registry.register(object())


def test_rule_without_detect_method():
    class InvalidRule:
        rule_id = "invalid"

    with pytest.raises(TypeError):
        RuleRegistry().register(InvalidRule())


@pytest.mark.parametrize(
    "rule_id",
    [None, 123, 0, "", "   ", [], {}],
)
def test_register_rejects_invalid_rule_ids(rule_id):
    registry = RuleRegistry()

    with pytest.raises(ValueError):
        registry.register(DummyRule(rule_id))


def test_get_all_preserves_registration_order():
    registry = RuleRegistry()
    first = DummyRule("first")
    second = DummyRule("second")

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


def test_unregister_unknown_rule():
    registry = RuleRegistry()

    with pytest.raises(KeyError, match="not registered"):
        registry.unregister("missing")


def test_get_unregistered_rule():
    registry = RuleRegistry()

    with pytest.raises(KeyError, match="not registered"):
        registry.get("missing")


def test_independent_registries():
    first_registry = RuleRegistry()
    second_registry = RuleRegistry()

    first_rule = DummyRule("first")
    second_rule = DummyRule("second")

    first_registry.register(first_rule)
    second_registry.register(second_rule)

    assert first_registry.get_all() == (first_rule,)
    assert second_registry.get_all() == (second_rule,)


def test_reregister_after_unregister():
    registry = RuleRegistry()
    first = DummyRule()

    registry.register(first)
    registry.unregister("dummy_rule")

    second = DummyRule()
    registry.register(second)

    assert registry.get("dummy_rule") is second
    assert len(registry) == 1


def test_registration_order_after_removal_and_reregistration():
    registry = RuleRegistry()

    first = DummyRule("first")
    second = DummyRule("second")
    third = DummyRule("third")

    registry.register(first)
    registry.register(second)
    registry.register(third)

    registry.unregister("second")

    replacement = DummyRule("second")
    registry.register(replacement)

    assert registry.get_all() == (first, third, replacement)


def test_get_all_returns_isolated_collection():
    registry = RuleRegistry()
    first = DummyRule("first")

    registry.register(first)

    returned = registry.get_all()

    assert isinstance(returned, tuple)

    with pytest.raises(AttributeError):
        returned.append(DummyRule("second"))

    assert registry.get_all() == (first,)


def test_rule_id_mutation_is_rejected():
    registry = RuleRegistry()
    rule = DummyRule("original")

    registry.register(rule)
    rule.rule_id = "changed"

    with pytest.raises(ValueError, match="rule_id"):
        registry.get_all()


def test_get_rejects_rule_id_mutation():
    registry = RuleRegistry()
    rule = DummyRule("original")

    registry.register(rule)
    rule.rule_id = "changed"

    assert registry.contains("original")
    assert not registry.contains("changed")

    with pytest.raises(ValueError, match="rule_id"):
        registry.get("original")
