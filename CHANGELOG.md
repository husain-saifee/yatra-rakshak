# Changelog

All notable changes to **YatraRakshak** are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [2.0.0] - 2026-12-16

### Fixed
- Unified backend SQLite schema under `backend/app/models.py` (`password_hash`, alert coordinates, `resolved` flag) and removed duplicate root model/database scripts.
- Rewrote `backend/seed_db.py` with deterministic seeding (`Faker.seed(42)`, `random.Random(42)`), direct `bcrypt` password hashing, verifiable `Blockchain` ID chains, and `--help` CLI support.
- Fixed double `/api/v1` router prefix in `backend/app/routers/actions.py`, implemented `GET /api/v1/tourists/me`, `POST /api/v1/authorities/alerts/{alert_id}/resolve`, and JSON `FIRLogCreate` support.
- Fixed `POST /api/v1/update-location/{tourist_id}` route alignment, `404` handling, live geofence persistence, and WebSocket cleanup guards.
- Replaced hardcoded mocks in `frontend/src/services/api.js`, `Dashboard.jsx`, and `AuthorityDashboard.jsx` with real JWT authentication, 1-click demo login, live WebSocket streams, and working accessibility SOS dispatch.
- Separated `useAuth` and `useAlerts` hooks and fixed `DigitalIdCard` score text contrast and ESLint errors (`0` errors).

### Changed
- Redesigned UI with a calm `swiss-minimal` daylight and dark theme (`prefers-color-scheme`), tabular numerals, reduced-motion support, and tabbed incident/search command panel.
- Added automated backend (`unittest`) and frontend (`node --test`) suites plus GitHub Actions CI.
