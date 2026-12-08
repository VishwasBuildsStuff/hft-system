# Local API

Base URL: `http://localhost:8000/api`. Interactive OpenAPI docs are at `/docs`.

- `GET /health`
- `GET, POST /blueprints`; `GET, PUT, DELETE /blueprints/{id}`
- `POST /compiler/compile`, `/compiler/validate`, `/compiler/generate`
- `GET /compilations` for recent recorded compiler runs
- `GET, POST /questions`; `GET, PUT, DELETE /questions/{id}`
- `GET /papers`; `GET, DELETE /papers/{id}`; `GET /papers/{id}/pdf`

Generation accepts `{ "source_code": "...", "blueprint_id": 1, "seed": 42 }`. Compiler errors and insufficient question coverage return HTTP 422 with structured diagnostics or section-specific shortages. Unknown record IDs return 404. Question deletion returns 409 while a saved paper references the question. Question filters include `search`, `unit`, `difficulty`, `marks`, `question_type`, and `course_outcome`.
