from dataclasses import dataclass
from typing import Any, Dict, List, Optional

import numpy as np

from .config import settings


@dataclass
class Anomaly:
    metric_type: str
    label_values: Dict[str, str]
    latest_value: float
    mean: float
    stddev: float
    zscore: float


def _series_to_values(series: Dict[str, Any]) -> Optional[List[float]]:
    """Convert Prometheus time-series result to list of float values."""
    values: List[float] = []
    for _, value in series.get("values", []):
        try:
            values.append(float(value))
        except (TypeError, ValueError):
            continue
    return values or None


def _detect_for_metric(metric_type: str, prom_result: List[Dict[str, Any]]) -> List[Anomaly]:
    anomalies: List[Anomaly] = []
    for series in prom_result:
        values = _series_to_values(series)
        if not values or len(values) < settings.min_samples:
            continue

        arr = np.array(values)
        mean = float(arr.mean())
        std = float(arr.std(ddof=1)) if len(arr) > 1 else 0.0
        latest = float(arr[-1])

        if std == 0.0:
            continue

        zscore = (latest - mean) / std
        if abs(zscore) >= settings.zscore_threshold:
            anomalies.append(
                Anomaly(
                    metric_type=metric_type,
                    label_values=series.get("metric", {}),
                    latest_value=latest,
                    mean=mean,
                    stddev=std,
                    zscore=zscore,
                )
            )
    return anomalies


def detect_anomalies(
    latency_result: List[Dict[str, Any]],
    error_rate_result: List[Dict[str, Any]],
    cpu_result: List[Dict[str, Any]],
    memory_result: List[Dict[str, Any]],
) -> List[Anomaly]:
    anomalies: List[Anomaly] = []
    anomalies.extend(_detect_for_metric("latency_p95", latency_result))
    anomalies.extend(_detect_for_metric("error_rate", error_rate_result))
    anomalies.extend(_detect_for_metric("cpu", cpu_result))
    anomalies.extend(_detect_for_metric("memory", memory_result))
    return anomalies

