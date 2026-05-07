# Backend Performance Monitor

A production-grade backend observability platform built with microservices architecture, real-time monitoring, alerting, and load testing.

## Architecture

```mermaid
graph TD
    A[Locust Load Testing :8089] --> B[Auth Service FastAPI :8001]
    A --> C[Main API FastAPI :8000]
    B --> C
    C --> D[PostgreSQL Database :5432]
    C --> E[Prometheus :9090]
    E --> F[Alertmanager :9093]
    E --> G[Grafana Dashboard :3000]
    F --> C
```
## Screenshots

### Grafana Dashboard — 8 Live Monitoring Panels
![Grafana Dashboard](screenshots/grafana.png)

### Locust Load Test — 50 Concurrent Users
![Locust Charts](screenshots/locust.png)

### Docker — 7 Containerized Services Running
![Docker Desktop](screenshots/docker.png)

## Tech Stack
- **FastAPI** — Main backend API with business logic
- **Auth Service** — JWT authentication microservice
- **PostgreSQL** — Persistent database with real data
- **Prometheus** — Metrics collection every 5 seconds
- **Alertmanager** — Automated alerting on performance regressions
- **Grafana** — Real-time observability dashboard (8 panels)
- **Locust** — Load testing with 50+ concurrent users
- **Docker Compose** — Full stack orchestration

## Features
- Real-time API monitoring (request rate, P95 latency, error rate)
- Custom business metrics (orders/min, revenue by product, active users)
- DB query performance tracking (select, insert, join)
- JWT-based auth with inter-service communication
- Automated alerts when latency > 300ms or error rate > 10%
- Load tested with 50 concurrent users at 6.99 RPS

## Dashboard Panels
1. Request Rate per Endpoint
2. P95 Latency by Endpoint
3. Error Rate (5xx)
4. Total Requests by Endpoint
5. Orders Per Minute
6. Revenue Per Minute by Product
7. Active Users
8. DB Query Duration P95

## Run Locally
```bash
docker compose up --build
```

| Service | URL |
|---|---|
| FastAPI | http://localhost:8000 |
| Auth Service | http://localhost:8001 |
| Grafana | http://localhost:3000 |
| Prometheus | http://localhost:9090 |
| Alertmanager | http://localhost:9093 |
| Locust | http://localhost:8089 |

## Alert Rules
- **HighLatency** — P95 latency > 300ms for 10s
- **HighErrorRate** — Error rate > 10% for 10s  
- **LowOrderRate** — Orders < 1/min for 30s

## Technical Highlights
- Architected production-grade observability platform with 7 containerized microservices using Docker Compose, monitoring 6 REST API endpoints in real time
- Engineered JWT authentication microservice using FastAPI with inter-service token verification, securing protected routes across distributed services
- Built real-time alerting pipeline using Prometheus Alertmanager, automatically triggering webhook alerts when P95 latency exceeded 300ms
- Integrated PostgreSQL with async query tracking, monitoring select/insert/join performance via custom Prometheus histograms in Grafana
- Simulated 50 concurrent users using Locust load testing, sustaining 6.99 RPS with 99% success rate under peak load