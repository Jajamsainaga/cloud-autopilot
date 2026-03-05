FROM python:3.11-slim AS base

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=off \
    PIP_DISABLE_PIP_VERSION_CHECK=on

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
  && rm -rf /var/lib/apt/lists/*

COPY pyproject.toml ./
COPY src ./src

RUN pip install --upgrade pip \
  && pip install .

EXPOSE 8000

ENV INCIDENT_DETECTOR_SERVICE_NAME=incident-detector

CMD ["uvicorn", "incident_detector.main:app", "--host", "0.0.0.0", "--port", "8000"]

