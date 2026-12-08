# API Gateway & Rate Limiting Platform

A Python portfolio project built with FastAPI, Redis, SQLAlchemy, SQLite, HTTPX, and Docker.

## Features
- API-key authentication and configurable client quotas.
- Atomic Redis sorted-set sliding-window rate limiter.
- In-memory fallback for single-process local testing.
- Reverse proxy to one configured upstream service.
- HTTP 429 responses with Retry-After and X-RateLimit headers.
- Admin endpoints to register clients and inspect traffic metrics.
- SQLite request history and web dashboard.

## Windows setup (PowerShell)
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload
```
Dashboard: http://127.0.0.1:8000
Swagger: http://127.0.0.1:8000/docs
Health: http://127.0.0.1:8000/health

If Redis is not running, local in-memory limiting is used. It is process-local and unsuitable for multiple workers. Recommended Redis mode:
```powershell
docker compose up --build
```

## Try it
Demo gateway key: `demo-key-change-me`
```powershell
$headers = @{ "X-API-Key" = "demo-key-change-me" }
Invoke-RestMethod -Uri "http://127.0.0.1:8000/gateway/get" -Headers $headers
```
Repeat more than 10 requests in 60 seconds to see HTTP 429. The default upstream is httpbin.org. Set `UPSTREAM_BASE_URL` to a backend you own or are authorized to test.

## Admin API
Demo admin header: `X-Admin-Token: admin-demo-token`
- `POST /admin/clients` creates a client and API key.
- `GET /admin/clients` lists clients.
- `GET /admin/metrics` returns request metrics.

## Tests
```powershell
pytest -v
```

