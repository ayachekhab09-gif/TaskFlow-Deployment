# TaskFlow-Deployment

A containerized **FastAPI** service monitored with **Prometheus** and verified with **pytest**, built as part of the *Software Deployment and Maintenance* coursework.

## Highlights
- **FastAPI REST Service:** Health check (`/health`) and Prometheus metrics endpoint (`/metrics`).
- **Automated Testing:** Unit and endpoint verification with `pytest`.
- **Containerization:** Multi-step `Dockerfile` using `python:3.12-slim` and Uvicorn.
- **Observability Stack:** `docker-compose.yml` orchestrating `taskflow-api` and `taskflow-prometheus` with scrape targets verified as `UP`.

## Project Structure
```text
TaskFlow-Deployment/
├── app/
│   └── main.py              # FastAPI application, /health, and /metrics
├── tests/
│   └── test_main.py         # Automated pytest suite
├── Dockerfile               # API container image definition
├── docker-compose.yml       # Orchestrates API + Prometheus services
├── prometheus.yml           # Scrape config targeting api:8000
├── requirements.txt         # Python dependencies
├── .gitignore               # Excludes venv, caches, and secrets
└── README.md
