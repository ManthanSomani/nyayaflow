# Development guide

## Layout

```text
components/                 Role dashboards and shared UI
services/api.ts             Typed HTTP/session client
services/geminiService.ts   Server-backed drafting adapter
services/schedulingService.ts Browser schedule presentation
backend/app/main.py         FastAPI routes and authorization
backend/app/models.py       SQLAlchemy models
backend/app/seed.py         Reproducible demo users/cases
backend/app/prediction.py   Explainable rule baseline
backend/app/scheduler.py    Constraint scheduler
backend/tests/              Pytest unit suites
docs/                       Engineering documentation
```

## Environment setup

Copy `.env.example` for Vite and `backend/.env.example` for FastAPI. Do not commit `.env`, databases, tokens, or keys. Vite only receives `VITE_API_URL`; `GEMINI_API_KEY`, `DATABASE_URL`, and `JWT_SECRET` are server-only.

PostgreSQL URLs beginning with `postgres://` are normalized to SQLAlchemy's `postgresql+psycopg://` dialect. The local default creates `backend/nyayaflow.db`.

## Making changes

Keep domain logic pure and testable. New prediction branches belong in `prediction.py`; scheduling constraints belong in `scheduler.py`; request contracts belong in `schemas.py`; route authorization must use `current_user` or `require_roles`. Do not introduce opaque accuracy claims or legal-outcome recommendations.

For a new status transition, update the TypeScript enum, validate the backend status contract, define which roles can perform it, add a unit/integration test, and update the API/security docs.

## Definition of done

- `npm run typecheck` and `npm run build` pass.
- `pytest -q` passes in `backend/`.
- `npm audit --omit=dev` reports no production vulnerabilities at the configured threshold.
- A real API path, authorization rule, loading state, error state, and deterministic fallback exist where applicable.
- No secret is bundled into `dist/`.
- Prototype and non-affiliation disclosures remain visible.
