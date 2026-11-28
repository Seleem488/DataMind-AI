"""Shared utilities for handling complex and unhashable values."""

from collections.abc import Mapping
from typing import Any

import numpy as np
import pandas as pd


def _is_missing_scalar(value: Any) -> bool:
    """Return whether a value is a scalar missing value."""
    try:
        result = pd.isna(value)
    except (TypeError, ValueError):
        return False

    return isinstance(result, (bool, np.bool_)) and bool(result)


def make_hashable(value: Any) -> Any:
    """Normalize common nested values into hashable representations."""

    if _is_missing_scalar(value):
        return ("__missing__",)

    if isinstance(value, np.ndarray):
        return (
            "__ndarray__",
            str(value.dtype),
            value.shape,
            make_hashable(value.tolist()),
        )

    if isinstance(value, list):
        return (
            "__list__",
            tuple(make_hashable(item) for item in value),
        )

    if isinstance(value, tuple):
        return (
            "__tuple__",
            tuple(make_hashable(item) for item in value),
        )

    if isinstance(value, Mapping):
        return (
            "__mapping__",
            frozenset(
                (
                    make_hashable(key),
                    make_hashable(item),
                )
                for key, item in value.items()
            ),
        )

    if isinstance(value, set):
        return (
            "__set__",
            frozenset(make_hashable(item) for item in value),
        )

    if isinstance(value, frozenset):
        return (
            "__frozenset__",
            frozenset(make_hashable(item) for item in value),
        )

    try:
        hash(value)
    except TypeError as exc:
        raise TypeError(
            "Unsupported unhashable value type: "
            f"{type(value).__name__}"
        ) from exc

    return value
