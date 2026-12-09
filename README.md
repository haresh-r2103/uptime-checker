# Uptime Checker

Submit a URL, check whether it responds, and review the history of checks.

- Backend: FastAPI (in-memory storage, no database)
- Frontend: static HTML + vanilla JS
- Deploy: Render (see `render.yaml`)

## Run locally

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000

## Endpoints

| Method | Path      | Purpose                    |
| ------ | --------- | -------------------------- |
| POST   | `/api/checks` | Check a URL. `{"url": "..."}` -> `201` with the record.<br>`422` invalid URL, `502` target unreachable |
| GET    | `/api/checks` | Check history, newest first. `?limit=1..200` (default 50)<br>`422` limit out of range |
| GET    | `/health`     | Liveness probe |
| GET    | `/`           | Frontend page |
| GET    | `/docs`       | Interactive API docs |

All errors share one shape: `{"error": {"code": "...", "message": "..."}}`

## Storage

History lives in a `deque(maxlen=200)` in process memory — no database. It is
cleared by a restart, a redeploy, or Render free-tier idle spin-down.
