"""Unified data quality report models."""

from dataclasses import dataclass

from ..detection.models import DetectionReport
from ..profiling import DatasetProfile


@dataclass(frozen=True)
class DataQualityReport:
    """Combines dataset profiling and data quality detection results."""

    profile: DatasetProfile
    detection: DetectionReport

    def to_dict(self) -> dict:
        return {
            "profile": self.profile.to_dict(),
            "detection": self.detection.to_dict(),
        }
