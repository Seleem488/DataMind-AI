"""Data quality orchestration service."""

import pandas as pd

from ..detection.engine import DetectionEngine
from ..detection.registry import RuleRegistry
from ..profiling import profile_dataframe
from .defaults import build_default_registry
from .models import DataQualityReport


class DataQualityService:
    """Coordinates dataset profiling and detection."""

    def __init__(
        self,
        registry: RuleRegistry | None = None,
        unique_columns: list[str] | None = None,
    ) -> None:
        if registry is not None and unique_columns is not None:
            raise ValueError(
                "Provide either registry or unique_columns, not both."
            )

        self.registry = (
            registry
            if registry is not None
            else build_default_registry(unique_columns)
        )

        self.engine = DetectionEngine(self.registry)

    def analyze(self, df: pd.DataFrame) -> DataQualityReport:
        """Profile and detect data quality issues without modifying input."""

        profile = profile_dataframe(df)
        detection = self.engine.run(df)

        return DataQualityReport(
            profile=profile,
            detection=detection,
        )
