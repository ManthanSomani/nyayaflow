# NyayaFlow

[Live frontend](https://nyayaflow-sigma.vercel.app/) · [API health](https://nyayaflow-api.onrender.com/health)

NyayaFlow is an independent engineering portfolio prototype for court scheduling and online dispute resolution workflows. It combines role-based React dashboards with a FastAPI API, PostgreSQL-compatible persistence, deterministic demo cases, constraint-aware scheduling, explainable rules, and optional server-side Gemini drafting.

> NyayaFlow is not affiliated with, endorsed by, or operated by the Indian judiciary or any government body. It is not a filing system, legal service, or decision-making product. Do not submit real cases, identities, evidence, or personal data.

## What changed from the hackathon version

- Replaced browser/local-storage authentication with server-verified JWT sessions and role guards
- Added a FastAPI persistence layer supporting PostgreSQL in deployment and SQLite locally
- Replaced random case generation with a reproducible seed set
- Moved Gemini calls behind the API so keys never enter the browser bundle
- Added deterministic, inspectable scheduling and prediction baselines
- Connected every role dashboard to API-backed case hydration
- Added real API case creation and status updates
- Added local Tailwind compilation and removed runtime CDN dependencies
- Added 13 unit tests for authentication, prediction, priority, and scheduling constraints
- Added explicit prototype/non-affiliation disclosures and complete engineering documentation

## Architecture

```mermaid
flowchart LR
    U["Citizen / Lawyer / Judge<br/>Mediator / Arbitrator"] --> V["React + TypeScript<br/>Vercel"]
    V -->|"JWT + JSON"| A["FastAPI<br/>Render"]
    A --> P["PostgreSQL<br/>Render"]
    A --> R["Deterministic prediction<br/>and scheduler rules"]
    A -->|"Optional, server-side"| G["Gemini API"]
    G -. "unavailable" .-> T["Transparent template fallback"]
    T --> A
```

## Demo access

Choose a role on the login screen. The ID field is filled automatically (`DEMO-JUDGE`, `DEMO-CITIZEN`, and so on). The public portfolio secret is `9999999999`.

This login proves role-aware server authorization, not real identity assurance. A production judicial application would require an approved identity provider, MFA, organizational provisioning, and formal authorization policy.

## Run locally

Prerequisites: Node.js 20+, npm, and Python 3.11+.

```bash
npm ci
copy .env.example .env
npm run dev
```

In another terminal:

```bash
cd backend
python -m venv .venv
.venv/Scripts/pip install -r requirements.txt
copy .env.example .env
.venv/Scripts/python run.py
```

The browser runs at `http://localhost:3000`; the API and interactive OpenAPI docs are at `http://localhost:8000` and `/docs`.

## Verification

```bash
npm run typecheck
npm run build
cd backend
.venv/Scripts/python -m pytest -q
```

Current baseline: 13 backend tests. The production frontend dependency audit reports zero known vulnerabilities.

## Documentation

- [Development guide](docs/DEVELOPMENT.md)
- [API reference](docs/API.md)
- [Architecture and scheduling](docs/ARCHITECTURE.md)
- [Deployment runbook](docs/DEPLOYMENT.md)
- [Security, ethics, and limitations](docs/SECURITY.md)

## Scope and limitations

- Prediction outputs are deterministic rules, not trained accuracy claims and not legal recommendations.
- Scheduling demonstrates time-window, duration, and delay-buffer constraints; it does not model every procedural rule, calendar, courtroom, or participant conflict.
- Uploaded files are represented by filenames in the UI and are not transferred or stored.
- Generated agreement text is an unverified demo draft and must not be treated as legal advice or an enforceable instrument.
- Free hosting can cold-start, and free Render PostgreSQL databases expire after 30 days.

## License

No license has been granted yet. Treat the repository as source-available for review until a license is added.
