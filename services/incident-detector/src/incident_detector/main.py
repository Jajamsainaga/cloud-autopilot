import asyncio
import contextlib
import logging
from contextlib import asynccontextmanager
from datetime import timedelta

from fastapi import FastAPI

from .config import settings
from .prometheus_client import PrometheusClient
from .anomaly_detector import detect_anomalies
from .kafka_producer import IncidentProducer

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("incident_detector")

prom_client: PrometheusClient | None = None
incident_producer: IncidentProducer | None = None
_background_task: asyncio.Task | None = None


async def _monitor_loop() -> None:
    global prom_client, incident_producer
    assert prom_client is not None
    assert incident_producer is not None

    while True:
        try:
            latency_result = await prom_client.query_range(
                settings.latency_query,
                lookback=timedelta(minutes=10),
                step=30,
            )
            error_rate_result = await prom_client.query_range(
                settings.error_rate_query,
                lookback=timedelta(minutes=10),
                step=30,
            )
            cpu_result = await prom_client.query_range(
                settings.cpu_query,
                lookback=timedelta(minutes=10),
                step=30,
            )
            memory_result = await prom_client.query_range(
                settings.memory_query,
                lookback=timedelta(minutes=10),
                step=30,
            )

            anomalies = detect_anomalies(
                latency_result=latency_result,
                error_rate_result=error_rate_result,
                cpu_result=cpu_result,
                memory_result=memory_result,
            )
            logger.info("Detected %d anomalies", len(anomalies))

            for anomaly in anomalies:
                await incident_producer.publish_incident(anomaly)

        except Exception as exc:  # noqa: BLE001
            logger.exception("Error in monitor loop: %s", exc)

        await asyncio.sleep(settings.poll_interval_seconds)


@asynccontextmanager
async def lifespan(app: FastAPI):
    global prom_client, incident_producer, _background_task

    logger.info("Starting incident-detector service")
    prom_client = PrometheusClient()
    incident_producer = IncidentProducer()

    await incident_producer.start()
    _background_task = asyncio.create_task(_monitor_loop())

    try:
        yield
    finally:
        logger.info("Shutting down incident-detector service")
        if _background_task:
            _background_task.cancel()
            with contextlib.suppress(asyncio.CancelledError):
                await _background_task
        if prom_client:
            await prom_client.aclose()
        if incident_producer:
            await incident_producer.stop()


app = FastAPI(title="Cloud Autopilot - Incident Detector", lifespan=lifespan)


@app.get("/healthz")
async def health() -> dict:
    return {"status": "ok", "service": settings.service_name}

