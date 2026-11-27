"""Registry for managing data quality detection rules."""

from collections.abc import Iterator

from .models import DetectionRule


class RuleRegistry:
    """Register, retrieve, and manage detection rules."""

    def __init__(self) -> None:
        self._rules: dict[str, DetectionRule] = {}

    def register(self, rule: DetectionRule) -> None:
        """Register a detection rule."""

        rule_id = getattr(rule, "rule_id", None)

        if not isinstance(rule_id, str) or not rule_id.strip():
            raise ValueError("Rule must have a non-empty string rule_id.")

        if not callable(getattr(rule, "detect", None)):
            raise TypeError("Rule must implement a callable detect() method.")

        if rule_id in self._rules:
            raise ValueError(f"Rule already registered: {rule_id}")

        self._rules[rule_id] = rule

    def unregister(self, rule_id: str) -> DetectionRule:
        """Remove and return a registered rule."""

        try:
            return self._rules.pop(rule_id)
        except KeyError:
            raise KeyError(f"Rule not registered: {rule_id}") from None

    def get(self, rule_id: str) -> DetectionRule:
        """Retrieve a rule by its identifier."""

        try:
            return self._rules[rule_id]
        except KeyError:
            raise KeyError(f"Rule not registered: {rule_id}") from None

    def get_all(self) -> tuple[DetectionRule, ...]:
        """Return all registered rules in registration order."""

        return tuple(self._rules.values())

    def contains(self, rule_id: str) -> bool:
        """Check whether a rule is registered."""

        return rule_id in self._rules

    def __len__(self) -> int:
        return len(self._rules)

    def __iter__(self) -> Iterator[DetectionRule]:
        return iter(self.get_all())
