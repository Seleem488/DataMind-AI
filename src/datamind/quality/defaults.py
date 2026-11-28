
"""Default detection rule registry factory."""

from ..detection.registry import RuleRegistry
from ..detection.rules.column_uniqueness import ColumnUniquenessRule
from ..detection.rules.constant_columns import ConstantColumnsRule
from ..detection.rules.duplicate_rows import DuplicateRowsRule
from ..detection.rules.missing_values import MissingValuesRule
from ..detection.rules.whitespace_only_values import (
    WhitespaceOnlyValuesRule,
)


def build_default_registry(
    unique_columns: list[str] | None = None,
) -> RuleRegistry:
    """Build a registry containing the default data quality rules.

    Column uniqueness detection is opt-in because uniqueness
    constraints depend on dataset business semantics.
    """
    registry = RuleRegistry()

    registry.register(MissingValuesRule())
    registry.register(WhitespaceOnlyValuesRule())
    registry.register(DuplicateRowsRule())
    registry.register(ConstantColumnsRule())

    if unique_columns is not None:
        registry.register(ColumnUniquenessRule(unique_columns))

    return registry
