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
| GET    | `/health` | Liveness probe             |
| GET    | `/`       | Frontend page              |
| GET    | `/docs`   | Interactive API docs       |
