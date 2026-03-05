from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="INCIDENT_DETECTOR_", case_sensitive=False)

    prometheus_base_url: str = "http://localhost:9090"
    kafka_bootstrap_servers: List[str] = ["localhost:9092"]
    kafka_incident_topic: str = "incident.detected.v1"

    # Polling / detection
    poll_interval_seconds: int = 30

    # PromQL queries
    latency_query: str = 'histogram_quantile(0.95, sum(rate(http_request_duration_seconds_bucket[5m])) by (le, service))'
    error_rate_query: str = 'sum(rate(http_requests_total{status=~"5.."}[5m])) by (service)'
    cpu_query: str = 'sum(rate(container_cpu_usage_seconds_total{image!=""}[5m])) by (pod)'
    memory_query: str = 'sum(container_memory_working_set_bytes{image!=""}) by (pod)'

    # Anomaly thresholds (z-score)
    zscore_threshold: float = 3.0
    min_samples: int = 5

    environment: str = "dev"
    cluster_name: str = "local"

    service_name: str = "incident-detector"


settings = Settings()
