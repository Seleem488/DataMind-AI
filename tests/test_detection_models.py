
import json
from datetime import datetime, timezone

import numpy as np
import pytest

from datamind.detection.models import (
    DetectionReport,
    Evidence,
    Finding,
    Recommendation,
    Severity,
)


def test_evidence_serializes_basic_values():
    evidence = Evidence(
        affected_row_indices=(1, 2),
        sample_values=("A", "B"),
        statistics={"missing_count": 2},
        details={"column": "name"},
    )

    result = evidence.to_dict()

    assert result["affected_row_indices"] == [1, 2]
    assert result["sample_values"] == ["A", "B"]
    assert result["statistics"] == {"missing_count": 2}
    assert result["details"] == {"column": "name"}


def test_finding_serializes_severity_enum():
    finding = Finding(
        rule_id="missing_values",
        severity=Severity.HIGH,
        title="Missing values",
        description="Missing values detected.",
        affected_rows=2,
        evidence=Evidence(),
        recommendation=Recommendation(
            action="Review",
            rationale="Investigate missing values.",
        ),
    )

    result = finding.to_dict()

    assert result["severity"] == "high"


def test_detection_report_serializes_nested_findings():
    finding = Finding(
        rule_id="missing_values",
        severity=Severity.MEDIUM,
        title="Missing values",
        description="Missing values detected.",
        affected_rows=1,
        evidence=Evidence(statistics={"missing_count": 1}),
        recommendation=Recommendation(
            action="Review",
            rationale="Investigate missing values.",
        ),
    )

    report = DetectionReport(
        row_count=10,
        column_count=2,
        findings=(finding,),
        executed_rules=("missing_values",),
    )

    result = report.to_dict()

    assert result["row_count"] == 10
    assert result["findings"][0]["severity"] == "medium"
    assert result["executed_rules"] == ["missing_values"]


def test_serialized_report_is_json_encodable():
    report = DetectionReport(
        row_count=5,
        column_count=1,
        executed_rules=("missing_values",),
    )

    encoded = json.dumps(report.to_dict())

    assert isinstance(encoded, str)


def test_numpy_integer_is_serialized_as_python_integer():
    evidence = Evidence(statistics={"count": np.int64(5)})

    result = evidence.to_dict()

    assert result["statistics"]["count"] == 5
    assert isinstance(result["statistics"]["count"], int)


def test_numpy_float_is_serialized_as_python_float():
    evidence = Evidence(statistics={"score": np.float64(0.75)})

    result = evidence.to_dict()

    assert result["statistics"]["score"] == 0.75
    assert isinstance(result["statistics"]["score"], float)


def test_numpy_array_is_serialized_as_nested_list():
    evidence = Evidence(
        sample_values=(np.array([[1, 2], [3, 4]]),)
    )

    result = evidence.to_dict()

    assert result["sample_values"] == [[[1, 2], [3, 4]]]


def test_datetime_is_serialized_as_iso_string():
    value = datetime(2026, 11, 28, 10, 30, tzinfo=timezone.utc)

    evidence = Evidence(details={"created_at": value})

    result = evidence.to_dict()

    assert result["details"]["created_at"] == "2026-11-28T10:30:00+00:00"


@pytest.mark.parametrize(
    "value",
    [
        float("nan"),
        float("inf"),
        float("-inf"),
        np.float64("nan"),
        np.float64("inf"),
        np.float64("-inf"),
    ],
)
def test_non_finite_floats_are_json_safe(value):
    evidence = Evidence(statistics={"value": value})

    result = evidence.to_dict()

    assert result["statistics"]["value"] is None
    json.dumps(result, allow_nan=False)
