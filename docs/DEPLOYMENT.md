# Deployment runbook

## Target topology

- Vercel: React/Vite frontend from repository root
- Render: FastAPI web service plus PostgreSQL via `render.yaml`
- Gemini: optional server-side key configured only in Render

## Backend and database

Create a Render Blueprint from this repository. Before first use, provide the `sync: false` values for `CORS_ORIGINS`, `DEMO_LOGIN_SECRET`, and optional `GEMINI_API_KEY`. The Blueprint generates `JWT_SECRET` and injects the PostgreSQL connection string.

The Blueprint pins `PYTHON_VERSION` to 3.12.11 so Render does not select a newer runtime that is incompatible with the pinned binary dependencies.

Free Render services can spin down, and free PostgreSQL expires after 30 days. This topology is appropriate for a portfolio demo, not production.

Verify `/health`, all five demo logins, `/api/me`, case list/create/update, schedule generation, role-denied requests, reset, and both AI source modes.

## Frontend

Import the repository in Vercel with the Vite preset. Set `VITE_API_URL=https://<render-service>/api` for preview and production. Deploy, then set `CORS_ORIGINS` on Render to the exact Vercel production and preview origins and redeploy the API.

## Release checklist

1. Run TypeScript/build, pytest, dependency audit, and secret scan.
2. Review the database and demo-data migration impact.
3. Deploy the API/database and complete health/integration checks.
4. Deploy a frontend preview and test each role, mobile layout, console, and network panel.
5. Promote the frontend, repeat smoke tests, and record deployed URLs/commit.

Never put `JWT_SECRET`, `DEMO_LOGIN_SECRET`, `DATABASE_URL`, or `GEMINI_API_KEY` in a `VITE_*` variable.
