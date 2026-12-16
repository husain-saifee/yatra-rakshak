# Contributing to YatraRakshak

Thank you for helping improve **YatraRakshak**.

## Local Development Setup

1. Clone the repository and copy `.env.example` to `.env` if customizing ports or keys.
2. Install backend dependencies and seed the local SQLite database:
   ```bash
   cd backend
   pip install -r requirements.txt
   python seed_db.py
   ```
3. Install frontend dependencies:
   ```bash
   cd frontend
   npm ci
   ```

## Running Tests & Quality Checks

Before opening a pull request, verify both stacks pass locally:

```bash
# Backend unit & API tests
cd backend && python -m unittest discover -s tests -v

# Frontend unit tests, lint, and production build
cd frontend && node --test tests/formatters.test.mjs && npm run lint && npm run build
```

## Pull Request Guidelines

- Keep changes focused and small; include tests for new endpoints, utilities, or bug fixes.
- Follow existing code style (PEP 8 for Python; ESLint flat config for React).
- Never commit `.env`, `.db`, `.log`, or `node_modules` artifacts.
