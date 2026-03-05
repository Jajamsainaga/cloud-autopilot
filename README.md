# Cloud Autopilot

**AI-driven cloud reliability platform** that automatically detects, diagnoses, and remediates failures in Kubernetes environments.

[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

## Overview

Cloud Autopilot is an event-driven reliability platform for Kubernetes (AWS EKS). It monitors metrics, detects anomalies, enriches incidents with AI root-cause analysis, and triggers automated remediation.

## Features

- **Incident Detection** – Monitors Prometheus metrics and detects anomalies (latency, error rate, CPU/memory) using statistical thresholds
- **Event-driven** – Kafka as the event backbone for incident and remediation events
- **Kubernetes-native** – Deploy with Helm; GitOps-ready

## Repository structure

```
cloud-autopilot/
├── services/
│   └── incident-detector/    # FastAPI service: Prometheus → anomaly detection → Kafka
├── helm/
│   └── charts/
│       └── incident-detector/  # Helm chart for GitOps / Argo CD
└── README.md
```

## Quick start

### Prerequisites

- Python 3.10+
- Prometheus (metrics source)
- Kafka (event bus)

### Run incident-detector locally

```bash
cd services/incident-detector
pip install .
uvicorn incident_detector.main:app --host 0.0.0.0 --port 8000
```

Health check: [http://localhost:8000/healthz](http://localhost:8000/healthz)

### Deploy with Helm

```bash
helm upgrade --install incident-detector ./helm/charts/incident-detector \
  --namespace platform --create-namespace
```

## Roadmap

- [ ] AI Root Cause service (LLM-based analysis)
- [ ] Auto Remediation service (restart, scale, rollback)
- [ ] Terraform modules (EKS, MSK, observability)
- [ ] GitHub Actions CI/CD
- [ ] React dashboard (health, incidents, remediations)
- [ ] Chaos engineering integration

## Tech stack

Terraform · AWS EKS · Docker · Kubernetes · Helm · Python · Kafka · Prometheus · Grafana · OpenTelemetry · GitHub Actions

## License

MIT
