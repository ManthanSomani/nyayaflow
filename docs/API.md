# API reference

Local origin: `http://localhost:8000`. FastAPI also publishes an interactive OpenAPI UI at `/docs`.

| Method | Path | Required role | Purpose |
|---|---|---|---|
| GET | `/health` | Public | Liveness and deterministic-data mode |
| POST | `/api/auth/login` | Public | Verify demo role/ID/secret and return JWT |
| GET | `/api/me` | Any session | Restore session identity |
| GET | `/api/cases?status=` | Any session | List persisted demo cases |
| POST | `/api/cases` | Citizen, Lawyer, Judge | Create and score a demo case |
| PATCH | `/api/cases/:id` | Judge, Mediator, Arbitrator | Change case status |
| POST | `/api/cases/reset` | Judge | Replace cases with deterministic seeds |
| POST | `/api/schedule` | Judge | Generate a bounded daily schedule |
| POST | `/api/ai/analyze` | Any session | Return explainable baseline analysis |
| POST | `/api/ai/agreement` | Lawyer, Mediator | Return Gemini or template agreement draft |

Protected requests use `Authorization: Bearer <token>`. Pydantic returns standard 422 validation responses; authorization failures use 401/403; unknown cases use 404.

The login body uses `role`, `id_number`, and `mobile`. Case responses retain camelCase field names to match the TypeScript domain model. AI responses always include a `source` so the UI can distinguish rules/template output from Gemini output.
