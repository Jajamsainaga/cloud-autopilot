import json
import logging
from datetime import datetime, timezone
from typing import Any, Dict, List

from aiokafka import AIOKafkaProducer

from .config import settings
from .anomaly_detector import Anomaly

logger = logging.getLogger(__name__)


class IncidentProducer:
    def __init__(self, bootstrap_servers: List[str] | None = None, topic: str | None = None):
        self.bootstrap_servers = bootstrap_servers or settings.kafka_bootstrap_servers
        self.topic = topic or settings.kafka_incident_topic
        self._producer: AIOKafkaProducer | None = None

    async def start(self) -> None:
        try:
            self._producer = AIOKafkaProducer(
                bootstrap_servers=self.bootstrap_servers,
                value_serializer=lambda v: json.dumps(v).encode("utf-8"),
            )
            await self._producer.start()
            logger.info("Kafka producer started for topic=%s", self.topic)
        except Exception as exc:  # noqa: BLE001
            logger.error("Failed to start Kafka producer: %s. Incidents will not be published.", exc)
            self._producer = None

    async def stop(self) -> None:
        if self._producer:
            await self._producer.stop()
            logger.info("Kafka producer stopped")

    async def publish_incident(self, anomaly: Anomaly) -> None:
        if not self._producer:
            logger.warning("Kafka producer not available, skipping incident publish")
            return

        incident_id = f"{settings.environment}-{settings.cluster_name}-{datetime.now(timezone.utc).timestamp()}"
        payload: Dict[str, Any] = {
            "id": incident_id,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "environment": settings.environment,
            "cluster": settings.cluster_name,
            "metric_type": anomaly.metric_type,
            "labels": anomaly.label_values,
            "latest_value": anomaly.latest_value,
            "mean": anomaly.mean,
            "stddev": anomaly.stddev,
            "zscore": anomaly.zscore,
            "detector_service": settings.service_name,
            "detection_method": "zscore_threshold",
            "severity": _severity_from_zscore(anomaly.zscore),
        }

        await self._producer.send_and_wait(self.topic, payload)
        logger.info(
            "Published incident %s (metric=%s severity=%s)",
            incident_id,
            anomaly.metric_type,
            payload["severity"],
        )


def _severity_from_zscore(z: float) -> str:
    az = abs(z)
    if az >= 5:
        return "critical"
    if az >= 3.5:
        return "high"
    if az >= 3.0:
        return "medium"
    return "low"

