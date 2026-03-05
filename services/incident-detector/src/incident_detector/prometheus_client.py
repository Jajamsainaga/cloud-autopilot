from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List

import httpx

from .config import settings


class PrometheusClient:
    def __init__(self, base_url: str | None = None):
        self.base_url = base_url or settings.prometheus_base_url
        self._client = httpx.AsyncClient(base_url=self.base_url, timeout=10.0)

    async def query_range(
        self,
        query: str,
        lookback: timedelta = timedelta(minutes=10),
        step: int = 30,
    ) -> List[Dict[str, Any]]:
        """Execute a range query and return the 'result' vector list."""
        end = datetime.now(timezone.utc)
        start = end - lookback

        params = {
            "query": query,
            "start": start.isoformat(),
            "end": end.isoformat(),
            "step": f"{step}s",
        }
        resp = await self._client.get("/api/v1/query_range", params=params)
        resp.raise_for_status()
        data = resp.json()
        if data.get("status") != "success":
            raise RuntimeError(f"Prometheus query failed: {data}")
        return data["data"]["result"]

    async def aclose(self) -> None:
        await self._client.aclose()
