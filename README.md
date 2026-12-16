<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/hero-dark.png" />
    <source media="(prefers-color-scheme: light)" srcset="assets/hero-light.png" />
    <img src="assets/hero-light.png" alt="YatraRakshak banner" width="100%" />
  </picture>

  <h3>Smart Tourist Safety Monitoring, Verified Digital IDs &amp; Real-Time Incident Response</h3>

  <p>
    <a href="https://github.com/husain-saifee/yatra-rakshak/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/husain-saifee/yatra-rakshak/ci.yml?branch=main&style=flat-square&color=0F5C6E" alt="CI Status" /></a>
    <a href="LICENSE"><img src="https://img.shields.io/github/license/husain-saifee/yatra-rakshak?style=flat-square&color=0F5C6E" alt="MIT License" /></a>
    <a href="https://github.com/husain-saifee/yatra-rakshak/commits/main"><img src="https://img.shields.io/github/last-commit/husain-saifee/yatra-rakshak?style=flat-square&color=0F5C6E" alt="Last Commit" /></a>
    <a href="https://github.com/husain-saifee/yatra-rakshak"><img src="https://img.shields.io/github/repo-size/husain-saifee/yatra-rakshak?style=flat-square&color=0F5C6E" alt="Repo Size" /></a>
    <img src="https://img.shields.io/badge/Python-3.13-0F5C6E?style=flat-square" alt="Python 3.13" />
    <img src="https://img.shields.io/badge/FastAPI-0.115-0F5C6E?style=flat-square" alt="FastAPI 0.115" />
    <img src="https://img.shields.io/badge/React-19-0F5C6E?style=flat-square" alt="React 19" />
  </p>
</div>

**YatraRakshak** helps tourism authorities monitor high-risk travel corridors while giving visitors tamper-evident Digital Tourist IDs and one-tap emergency dispatch. Built with FastAPI, Peewee SQLite, Shapely geofencing, WebSockets, and a calm `swiss-minimal` React + Leaflet interface supporting English, Hindi, and Bengali.

<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/authority-dark.png" />
    <source media="(prefers-color-scheme: light)" srcset="assets/authority-light.png" />
    <img src="assets/authority-light.png" alt="YatraRakshak Authority Monitoring Dashboard showing Northeast India map, clustered tourist pins, KPI cards, and active incident queue" width="100%" />
  </picture>
  <p><em>Authority Monitoring Dashboard displaying live regional tourist clusters, Shapely high-risk zone polygons, KPI counters, and the active incident queue.</em></p>
</div>

---

## Table of Contents

- [Features](#features)
- [Product Walkthrough & Telemetry](#product-walkthrough--telemetry)
- [Architecture](#architecture)
- [Quickstart](#quickstart)
- [Usage & API Examples](#usage--api-examples)
- [Configuration](#configuration)
- [Repository Layout](#repository-layout)
- [Testing](#testing)
- [Roadmap](#roadmap)
- [Contributing & License](#contributing--license)

---

## Features

- **Tamper-Evident Digital Tourist IDs**: SHA-256 hashed KYC documents paired with a multi-block hash ledger (`Blockchain.verify_chain`), validity dates, itinerary, and emergency contacts.
- **Live Geofence & Anomaly Monitoring**: Shapely polygon containment checks across monitored Northeast India corridors (`Kaziranga Buffer Zone`, `Restricted Forest Area`, `Wildlife Sanctuary Border`, `Cherrapunji Steep Gorge`) plus 4-hour inactivity and signal-dropout checks.
- **Instant SOS & Accessibility Dispatch**: One-tap panic signal (`POST /api/v1/panic/{tourist_id}`) and accessible text/voice emergency reporting persist critical alerts, deduct safety score, and stream real-time WebSocket updates to both portals.
- **Authority Command Queue**: Clustered Leaflet map, live KPI metrics, tabbed incident queue with one-click **Resolve** and **E-FIR** filing, tourist directory search, and zone-level risk chart.
- **Multilingual & Dual-Theme UI**: `i18next` translations (`en`, `hi`, `bn`) and a calm daylight/dark `swiss-minimal` theme honoring `prefers-color-scheme` and `prefers-reduced-motion`.

---

## Product Walkthrough & Telemetry

<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/tourist-dark.png" />
    <source media="(prefers-color-scheme: light)" srcset="assets/tourist-light.png" />
    <img src="assets/tourist-light.png" alt="YatraRakshak Tourist Dashboard displaying Priya Sharma's verified Digital Tourist ID, 100/100 safety score, panic action, and Shillong map" width="100%" />
  </picture>
  <p><em>Tourist Dashboard: Digital Tourist ID verification badge, live safety score, GPS check-in, and emergency SOS controls.</em></p>
</div>

<div align="center">
  <img src="assets/demo-flow.gif" alt="Interactive walkthrough from role sign-in through Tourist Dashboard, Profile, Authority Dashboard, and tourist search" width="100%" />
  <p><em>End-to-end interactive flow across Tourist Demo, Profile view, Authority Monitoring Dashboard, and live directory search.</em></p>
</div>

<div align="center">
  <img src="assets/zone-risk-overview.png" alt="Derived telemetry overview chart from live backend endpoints showing four monitored geofence zones and tourist safety score cohorts" width="100%" />
  <p><em>Deterministic seed telemetry measured directly from <code>/api/v1/high-risk-zones</code> and <code>/api/v1/active-tourists/locations</code> (<code>n = 24</code> tracked tourists).</em></p>
</div>

---

## Architecture

```mermaid
flowchart LR
  subgraph Client["Frontend (React 19 + Vite)"]
    TD["Tourist Portal\nDigital ID · SOS · Map"]
    AD["Authority Dashboard\nClusters · Queue · E-FIR"]
  end

  subgraph Server["Backend (FastAPI + APScheduler)"]
    AUTH["Auth Router\nJWT + bcrypt"]
    LOC["Location & Panic\nGeofencing + Scoring"]
    DASH["Dashboard & Actions\nStats · Search · E-FIR"]
    WS["WebSocket Managers\n/ws/alerts & /ws/updates/{id}"]
    SCHED["Periodic Checks\nInactivity & Dropout"]
  end

  DB[("SQLite / PostgreSQL\nPeewee ORM")]

  TD -- "REST (JWT)" --> AUTH
  TD -- "GPS / SOS" --> LOC
  AD -- "Stats / Search / E-FIR" --> DASH
  WS -- "Live Alerts" --> AD
  WS -- "Safety Alerts" --> TD
  LOC --> WS
  SCHED --> WS
  AUTH --> DB
  LOC --> DB
  DASH --> DB
  SCHED --> DB
```

---

## Quickstart

**Prerequisites:** Python `3.13+`, Node.js `22+`, npm `11+`.

### PowerShell (Windows)

```powershell
# 1. Install backend dependencies and seed deterministic demo data
cd backend
python -m pip install -r requirements.txt
python seed_db.py

# 2. Start the FastAPI server (Terminal 1)
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000

# 3. Install and run the React frontend (Terminal 2)
cd ..\frontend
npm ci
npm run dev
```

### Bash (macOS / Linux)

```bash
cd backend && python -m pip install -r requirements.txt && python seed_db.py
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 &
cd ../frontend && npm ci && npm run dev
```

Open `http://127.0.0.1:5173/login` and use either:
- **Quick Demo Access:** `Tourist Demo (Priya)` or `Authority Demo`
- **Credentials:** Tourist `priya.sharma@example.com` / `Password123`, Authority `police` / `100`

> [!NOTE]
> Use `python seed_db.py --help` to inspect CLI seeding options. Copy `.env.example` to `.env` and override `SECRET_KEY` and `DEMO_AUTHORITY_PASSWORD` before any non-local deployment.

---

## Usage & API Examples

Check live dashboard statistics from the seeded database:

```bash
curl -s http://127.0.0.1:8000/api/v1/stats
```

Example response from the seeded dataset:

```json
{
  "totalActiveTourists": 24,
  "highRiskZoneAlerts": 1,
  "activePanicSignals": 1,
  "safetyScoreAverage": 90.0,
  "totalUnresolvedAlerts": 3,
  "resolvedIncidents": 0,
  "highRiskZones": 4,
  "lastUpdated": "2026-12-16T09:24:25.808509+00:00"
}
```

Authenticate as a demo tourist and retrieve their verified Digital ID profile:

```powershell
$login = Invoke-RestMethod -Method Post -Uri "http://127.0.0.1:8000/api/v1/demo-login" -ContentType "application/json" -Body '{"role":"tourist"}'
Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/v1/tourists/me" -Headers @{ Authorization = "Bearer $($login.access_token)" }
```

---

## Configuration

| Variable | Default | Description |
|---|---|---|
| `DATABASE_URL` | `sqlite:///./smart_tourist.db` | Peewee database URI (`sqlite:///...` or Postgres vars) |
| `SECRET_KEY` | `yatra-rakshak-dev-secret-key-...` | HMAC-SHA256 signing key for JWT access tokens |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `720` | JWT expiration duration in minutes |
| `CORS_ORIGINS` | `http://localhost:5173,...` | Comma-separated allowed frontend origins |
| `DEMO_AUTHORITY_USERNAME` | `police` | Seeded authority officer username |
| `DEMO_AUTHORITY_PASSWORD` | `100` | Seeded authority officer password |
| `VITE_API_BASE_URL` | `http://127.0.0.1:8000/api/v1` | Backend REST base URL used by Vite frontend |
| `VITE_WS_BASE_URL` | `ws://127.0.0.1:8000` | Backend WebSocket base URL used by Vite frontend |

---

## Repository Layout

```text
yatra-rakshak/
├── .github/                  # CI workflow, Dependabot, issue & PR templates
├── assets/                   # Real light/dark captures, demo GIF, zone risk overview
├── backend/
│   ├── app/
│   │   ├── routers/          # auth, tourist_id, location, dashboard_data, actions
│   │   ├── anomaly_detection.py
│   │   ├── blockchain.py     # SHA-256 Digital ID hash chain
│   │   ├── crud.py
│   │   ├── database.py
│   │   ├── geofencing.py     # Shapely high-risk zone containment
│   │   ├── main.py           # FastAPI app, lifespan scheduler, WebSockets
│   │   ├── models.py
│   │   ├── schemas.py
│   │   ├── scoring_engine.py
│   │   ├── security.py       # bcrypt & PyJWT helpers
│   │   └── websocket.py
│   ├── tests/test_backend.py
│   ├── requirements.txt
│   └── seed_db.py
├── frontend/
│   ├── public/locales/       # en, hi, bn translation dictionaries
│   ├── src/
│   │   ├── components/       # DigitalIdCard, PanicButton, A11yModal, MapView, dashboard/
│   │   ├── context/          # AuthContext, AlertContext, hooks
│   │   ├── pages/            # LoginPage, RegistrationPage, Dashboard, AuthorityDashboard, ProfilePage
│   │   ├── services/api.js
│   │   └── utils/formatters.js
│   └── tests/formatters.test.mjs
├── .env.example
├── CHANGELOG.md
├── CONTRIBUTING.md
├── LICENSE
└── SECURITY.md
```

---

## Testing

<details>
<summary>Verified test, lint, and production build commands (all passing locally)</summary>

```powershell
# Backend unit & integration tests (7 tests)
cd backend
python -m unittest discover -s tests -v

# Frontend utility tests (4 tests), ESLint (0 errors), and Vite build
cd ..\frontend
node --test tests/formatters.test.mjs
npm run lint
npm run build
```

</details>

| Suite | Command | Verified Result |
|---|---|---|
| Backend API & Logic | `cd backend && python -m unittest discover -s tests -v` | `7/7` passed (`exit 0`) |
| Frontend Utilities | `cd frontend && node --test tests/formatters.test.mjs` | `4/4` passed (`exit 0`) |
| ESLint | `cd frontend && npm run lint` | `0` errors, `0` warnings (`exit 0`) |
| Vite Production Build | `cd frontend && npm run build` | Built `dist/` (`exit 0`) |

---

## Roadmap

- [ ] Implement full polyline route-deviation distance scoring against stored itineraries (replacing conceptual helper in `backend/app/anomaly_detection.py`).
- [ ] Add Vite dynamic `manualChunks` code-splitting for Leaflet and Recharts to shrink the main JS bundle under 500 kB.
- [ ] Complete `hi` and `bn` i18n coverage for authority dashboard headings and table labels.
- [ ] Add automated Playwright end-to-end tests into GitHub Actions CI.

---

## Stack, Contributing & License

- **Backend:** Python 3.13, FastAPI 0.115, Peewee 3.17, Shapely 2.0, Geopy 2.4, APScheduler 3.10, PyJWT 2.12, bcrypt 4.3
- **Frontend:** React 19, Vite 7, React Router 7, Leaflet 1.9, Recharts 3.2, i18next 25.5, Axios 1.12

See [CONTRIBUTING.md](CONTRIBUTING.md) for development guidelines, [SECURITY.md](SECURITY.md) for deployment hardening notes, and [CHANGELOG.md](CHANGELOG.md) for Phase 1 & Phase 2 release notes. Released under the [MIT License](LICENSE).
