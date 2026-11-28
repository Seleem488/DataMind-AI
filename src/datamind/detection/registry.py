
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

    @staticmethod
    def _validate_rule_identity(
        registered_id: str,
        rule: DetectionRule,
    ) -> None:
        """Ensure a registered rule retains its original identifier."""

        current_id = getattr(rule, "rule_id", None)

        if current_id != registered_id:
            raise ValueError(
                f"Registered rule identity mismatch: expected "
                f"'{registered_id}', got '{current_id}'. "
                "A rule's rule_id must remain unchanged while registered."
            )

    def unregister(self, rule_id: str) -> DetectionRule:
        """Remove and return a registered rule."""

        try:
            return self._rules.pop(rule_id)
        except KeyError:
            raise KeyError(f"Rule not registered: {rule_id}") from None

    def get(self, rule_id: str) -> DetectionRule:
        """Retrieve a rule after validating its registered identity."""

        try:
            rule = self._rules[rule_id]
        except KeyError:
            raise KeyError(f"Rule not registered: {rule_id}") from None

        self._validate_rule_identity(rule_id, rule)

        return rule

    def get_all(self) -> tuple[DetectionRule, ...]:
        """Return validated rules in registration order."""

        for registered_id, rule in self._rules.items():
            self._validate_rule_identity(registered_id, rule)

        return tuple(self._rules.values())

    def contains(self, rule_id: str) -> bool:
        """Check whether an identifier is registered."""

        return rule_id in self._rules

    def __len__(self) -> int:
        return len(self._rules)

    def __iter__(self) -> Iterator[DetectionRule]:
        return iter(self.get_all())
