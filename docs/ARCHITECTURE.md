# Architecture and scheduling

## Trust boundaries

The React client renders role-specific workflows and holds a short-lived JWT in session storage. FastAPI is the trust boundary: it verifies credentials and roles, validates case data, persists state, calculates rule outputs, schedules hearings, and optionally calls Gemini. SQLAlchemy targets PostgreSQL through `DATABASE_URL`, with SQLite as a zero-setup local fallback.

Local storage is only a render cache and offline seed fallback. After authentication, dashboards hydrate from `/api/cases`; browser state is not authoritative.

## Deterministic data

`backend/app/seed.py` uses `random.Random(42)` to create the same 25 clearly named demo cases. Labels and prediction values are calculated by inspectable rules rather than a synthetically trained model. Resetting the demo replaces the case table with this seed set.

## Prediction baseline

`prediction.py` returns settlement probability, delay probability, estimated duration, and a priority score. Inputs such as adjournments, document completeness, pending police reports, witness needs, age, and case type affect explicit branches. These outputs demonstrate an explainable software pipeline; they are not calibrated probabilities and must not be used for legal decisions.

## Scheduler constraints

`scheduler.py` sorts eligible cases by priority, schedules inside 09:30–16:30, respects estimated duration, adds a risk buffer for high-delay cases, and prevents overlaps. Unit tests cover ordering, working windows, buffers, capacity, empty inputs, and reproducibility.

## Trade-offs

- JWT demo auth makes authorization testable but is not judicial identity verification.
- SQLAlchemy keeps local and hosted setup simple; migrations should replace `create_all` before multi-version production use.
- Client caching gives an instant fallback but requires refresh-on-write discipline.
- Server-side Gemini protects the key and centralizes fallbacks, but generated text remains non-deterministic when enabled.
- Rule baselines are explainable and testable but cannot establish real-world model validity.
