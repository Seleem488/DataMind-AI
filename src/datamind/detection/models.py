
"""Shared data models for data quality detection."""

import math
from dataclasses import dataclass, field, fields, is_dataclass
from enum import Enum
from typing import Any, Mapping, Protocol, runtime_checkable

import numpy as np


class Severity(str, Enum):
    """Severity assigned to a detected data quality finding."""

    INFO = "info"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


def _to_json_safe(value: Any) -> Any:
    """Convert common Python values into JSON-compatible values."""

    if isinstance(value, Enum):
        return value.value

    if is_dataclass(value) and not isinstance(value, type):
        return {
            item.name: _to_json_safe(getattr(value, item.name))
            for item in fields(value)
        }

    if isinstance(value, Mapping):
        return {
            str(key): _to_json_safe(item)
            for key, item in value.items()
        }

    if isinstance(value, np.ndarray):
        return _to_json_safe(value.tolist())

    if isinstance(value, (list, tuple)):
        return [_to_json_safe(item) for item in value]

    if isinstance(value, (set, frozenset)):
        serialized_values = [
            _to_json_safe(item)
            for item in value
        ]

        return sorted(
            serialized_values,
            key=lambda item: (
                type(item).__name__,
                repr(item),
            ),
        )

    if isinstance(value, (float, np.floating)):
        numeric_value = float(value)

        if not math.isfinite(numeric_value):
            return None

        return numeric_value

    if value is None or isinstance(value, (str, int, bool)):
        return value

    if isinstance(value, np.integer):
        return int(value)

    if isinstance(value, np.bool_):
        return bool(value)

    if hasattr(value, "item") and callable(value.item):
        try:
            return _to_json_safe(value.item())
        except (ValueError, TypeError):
            pass

    if hasattr(value, "isoformat") and callable(value.isoformat):
        try:
            return value.isoformat()
        except (ValueError, TypeError):
            pass

    return str(value)


@dataclass(frozen=True)
class Evidence:
    """Evidence supporting a data quality finding."""

    affected_row_indices: tuple[int, ...] = ()
    sample_values: tuple[Any, ...] = ()
    statistics: Mapping[str, Any] = field(default_factory=dict)
    details: Mapping[str, Any] = field(default_factory=dict)
    affected_row_indices_truncated: bool = False
    sample_values_truncated: bool = False

    def to_dict(self) -> dict[str, Any]:
        return _to_json_safe(self)


@dataclass(frozen=True)
class Recommendation:
    """Suggested action without executing any transformation."""

    action: str
    rationale: str
    requires_approval: bool = True

    def to_dict(self) -> dict[str, Any]:
        return _to_json_safe(self)


@dataclass(frozen=True)
class Finding:
    """A standardized data quality detection result."""

    rule_id: str
    severity: Severity
    title: str
    description: str
    affected_rows: int
    evidence: Evidence
    recommendation: Recommendation
    column: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return _to_json_safe(self)


@dataclass(frozen=True)
class DetectionReport:
    """Aggregated results produced by the detection engine."""

    row_count: int
    column_count: int
    findings: tuple[Finding, ...] = ()
    executed_rules: tuple[str, ...] = ()

    @property
    def finding_count(self) -> int:
        return len(self.findings)

    def to_dict(self) -> dict[str, Any]:
        return _to_json_safe(self)


@runtime_checkable
class DetectionRule(Protocol):
    """Contract that every detection rule must implement."""

    @property
    def rule_id(self) -> str:
        ...

    def detect(self, df: Any) -> list[Finding]:
        ...
