
import pytest

from datamind.quality.defaults import build_default_registry


def test_default_registry_contains_four_general_rules():
    registry = build_default_registry()

    assert len(registry) == 4

    assert {
        rule.rule_id for rule in registry
    } == {
        "missing_values",
        "whitespace_only_values",
        "duplicate_rows",
        "constant_columns",
    }


def test_default_registry_has_deterministic_order():
    registry = build_default_registry()

    assert [
        rule.rule_id for rule in registry
    ] == [
        "missing_values",
        "whitespace_only_values",
        "duplicate_rows",
        "constant_columns",
    ]


def test_default_registry_can_include_uniqueness_rule():
    registry = build_default_registry(
        unique_columns=["Customer ID"]
    )

    assert len(registry) == 5

    assert "column_uniqueness" in {
        rule.rule_id for rule in registry
    }


def test_default_registry_rejects_invalid_unique_columns():
    with pytest.raises(ValueError):
        build_default_registry(unique_columns=[])


def test_default_registry_creates_independent_instances():
    first = build_default_registry()
    second = build_default_registry()

    assert first is not second
    assert first.get("missing_values") is not second.get("missing_values")
    assert (
        first.get("whitespace_only_values")
        is not second.get("whitespace_only_values")
    )
