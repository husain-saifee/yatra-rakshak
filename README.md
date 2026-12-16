# YatraRakshak: Smart Tourist Safety Monitoring & Incident Response System

**YatraRakshak** is a full-stack tourist safety monitoring, digital identity, and incident-response platform built for the Smart India Hackathon (SIH).

## Project Structure

- `backend/` — FastAPI + Peewee (SQLite) API server, WebSocket alert streams (`/ws/alerts`, `/ws/updates/{tourist_id}`), geofencing, anomaly detection, safety scoring engine, and APScheduler safety checks.
- `frontend/` — React 19 + Vite 7 web application (`yatra-rakshak-frontend`) with Tourist & Authority dashboards, Leaflet marker-clustered maps, Recharts risk charts, multilingual support (`en`, `hi`, `bn`), panic button, and accessibility modal.
- `INVESTOR_DEMO_RUNSHEET.md` — Demo walkthrough and persona scenarios.

## Quick Start

### Backend
```bash
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend
```bash
cd frontend
npm run dev
```
