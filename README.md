# InamixAI Wave 1

InamixAI is a prevention-first Digital Identity Protection Layer. This monorepo contains a PyCharm-ready Wave 1 scaffold with:

- FastAPI backend
- Next.js frontend
- PostgreSQL + Redis via Docker Compose
- Rule-based risk engine
- Session anomaly detection
- Link scanner heuristics
- Prevention actions
- Seed/demo friendly dashboard

## Monorepo Structure

```text
inamixai-wave1/
  apps/
    api/
    web/
  docs/
  infra/
  docker-compose.yml
```

## Quick Start

### 1) Start infrastructure

```bash
docker compose up --build
```

### 2) Backend only (local)

```bash
cd apps/api
python -m venv .venv
source .venv/bin/activate  # or .venv\Scripts\activate on Windows
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### 3) Frontend only (local)

```bash
cd apps/web
npm install
npm run dev
```

## Default URLs

- API: http://localhost:8000
- API Docs: http://localhost:8000/docs
- Web: http://localhost:3000

## Wave 1 Modules Included

- Auth foundation
- Users, devices, sessions, risk events, link scans, prevention actions
- Rule-based risk scoring
- Session anomaly scoring
- Risk explanation payloads
- Scam link scanning heuristics
- Dashboard aggregation endpoints
- Clean frontend dashboard shell

## Notes

- This is a serious scaffold intended to be extended into a larger 4-wave system.
- Wave 1 uses relational graph-ready identity edges instead of forcing a graph database too early.
- Use PyCharm to open the project root `inamixai-wave1`.
