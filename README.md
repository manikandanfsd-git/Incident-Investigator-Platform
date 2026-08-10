# Incident Investigator Platform (IIP)

AI-powered production incident investigation using **Claude Sonnet** (via OpenRouter).

Upload production log files, and the platform deterministically parses and normalizes them, then asks Claude Sonnet to act as a Principal SRE and reconstruct the incident: root cause, timeline, evidence, business impact, and remediation — grounded strictly in the logs you provided.

**Version 2** continues past the investigation into a **Stakeholder Communication Hub**: once a report exists, the same page can draft audience-specific communications — client, engineering, executive, support, and public status page — directly from that investigation's findings. Communications are editable drafts only; this platform never sends anything anywhere.

This is **not** a chatbot, a RAG system, or an agent framework. It investigates an incident from uploaded logs, produces a structured investigation report, and drafts stakeholder communications from that report — nothing more.

---

## Table of Contents

- [Architecture](#architecture)
- [Folder Structure](#folder-structure)
- [Installation & Setup](#installation--setup)
- [Environment Variables](#environment-variables)
- [Run Backend](#run-backend)
- [Run Frontend](#run-frontend)
- [Sample API Requests](#sample-api-requests)
- [Sample Data](#sample-data)
- [Error Handling](#error-handling)
- [Security](#security)
- [Testing](#testing)
- [Scope & Non-Goals](#scope--non-goals)

---

## Architecture

### Application flow

```
Upload Incident (title, description, .log/.txt/.json files)
        |
        v
Validate Files (extension, size, count)
        |
        v
Parse Files            <- deterministic, per-format parsers, NO AI
        |
        v
Normalize Logs         <- timestamps, severity, service, stacktrace extraction
        |
        v
Merge Timeline          <- sort chronologically across all files
        |
        v
Extract Critical Events <- regex-driven detection (errors, timeouts, deploys, config changes...)
        |
        v
Build Investigation Context
        |
        v
Generate Prompt          <- system prompt + JSON schema + evidence, assembled by PromptBuilder
        |
        v
Claude Sonnet (via OpenRouter)   <- ONLY investigates; never parses/sorts/regexes
        |
        v
Receive raw JSON text
        |
        v
Validate JSON  <- parsed + validated against the InvestigationReport schema
        |
        v
Dashboard (two-column: Incident Information | Investigation Report)
        |
        v
Stakeholder Communication Hub (on demand, "Generate Communications")
        |
        v
Reuse the investigation JSON          <- no re-investigation, no re-reading logs
        |
        v
Generate Prompt   <- comms persona + all 5 audience templates + JSON schema
        |
        v
Claude Sonnet (via OpenRouter)   <- ONE call drafts all 5 communications
        |
        v
Validate JSON  <- parsed + validated against the CommunicationBundle schema
        |
        v
5 editable tabs (Client, Engineering, Executive, Support, Status Page)
```

Everything above "Claude Sonnet" is deterministic Python — the AI is never responsible for parsing, sorting, or evidence extraction. It only reasons over evidence it's handed. The Communication Hub follows the identical shape a second time: one deterministic assembly step, one AI call, one schema-validated response — it never re-investigates and never re-reads the uploaded logs.

### Backend (FastAPI, layered + dependency-injected)

| Layer | Responsibility |
|---|---|
| `api/routes` | Thin HTTP handlers — request/response shaping only, no business logic |
| `api/deps.py` | Composition root — every service is constructed and wired here |
| `core` | Settings, constants, custom exceptions, logging, circuit breaker |
| `parsers` | `LogParser` interface + `TextLogParser` / `JsonLogParser` + factory — add a new file format by adding one class, nothing else changes (Open/Closed) |
| `models` | Domain objects (`LogEntry`, `CriticalEvent`, `InvestigationContext`, `PromptPayload`) |
| `services` | Parsing orchestration, timeline merge, critical-event extraction, context building, response validation, `InvestigationService` (the investigation orchestrator), `CommunicationService` (the communication orchestrator — mirrors `InvestigationService`'s shape one layer over), and `InvestigationMetricsBuilder` (deterministic counts/timings surfaced on the response) |
| `prompts` | `PromptBuilder` + system prompt / JSON schema / context / evidence sub-components for investigation, and their communication counterparts (`CommunicationPromptBuilder`, `CommunicationSystemPromptProvider`, the 5 audience templates in `communication_templates.py`, `CommunicationJsonSchemaProvider`, `CommunicationContextFormatter`) — both decoupled from the AI client the same way |
| `clients` | `AIProvider` interface + `OpenRouterClaudeProvider` — the **only** concrete AI implementation, used for both investigation and communication generation. Every other layer depends on the `AIProvider` interface, never on OpenRouter directly, so a future provider (Gemini, GPT, Bedrock) is a new class + one DI rebind, not a rewrite. `CommunicationChannel` is an interface-only seam (no implementation) for future delivery integrations — Outlook, Gmail, Slack, Teams, Jira — none of which are implemented; this platform only drafts, never sends |
| `schemas` | The camelCase wire contract — `InvestigationReport` / `InvestigateResponse` for investigations, `CommunicationBundle` / `CommunicationDraft` for communications. In both cases the JSON schema sent to Claude is generated directly from the Pydantic models that validate the response, so the prompt can never drift from the validator |

The `OpenRouterClaudeProvider` implements production-grade request handling: exponential backoff with jitter on transient failures (429/500/502/503/529), no retry on client errors (400/401/403/404), a circuit breaker that stops calling a persistently failing upstream, Anthropic prompt-caching on the system prompt, and structured per-request observability logging (latency, token usage, cache hit rate) correlated via a request ID that's returned in both the JSON error body and the `X-Request-ID` response header. Both `generate_investigation()` and `generate_communications()` share this same resilience path internally.

### Frontend (Next.js 15 App Router + TypeScript + Tailwind)

- `app/page.tsx` — landing page + upload form (React Hook Form + Zod validation), with a simulated staged progress indicator (`components/LoadingProgress.tsx`) while the investigation runs
- `app/result/page.tsx` — the investigation dashboard, continuing into the Stakeholder Communication Hub
- `components/ui/` — small shadcn-style primitives (Button, Card, Input, Badge, Alert, Tabs, ...) — no external UI/menu library; everything is hand-rolled to match
- `components/dashboard/` — one component per report section (severity badge, confidence meter, timeline, root cause, evidence, recommendations, postmortem, incident summary, metadata/metrics grids, confidence explanation), plus `CommunicationHub`/`CommunicationTabPanel` (the 5-tab draft editor) and `ExportCenter`
- `services/api.ts`, `services/communicationsApi.ts` — the only places that call the backend, both built on the shared `services/http.ts` request helper
- `lib/communication.ts` — normalizes the three differing communication response shapes into one common editable-field form so components never branch on audience
- `lib/metrics.ts`, `lib/confidence.ts` — client-side derivation of the metrics/confidence-explanation cards from data already in the response; no extra backend calls
- `lib/download.ts`, `lib/investigationExport.ts`, `lib/communicationExport.ts` — client-side only Markdown/JSON/TXT export (PDF is an intentionally disabled "Coming Soon")
- `types/investigation.ts`, `types/communication.ts` — mirror the backend's wire schemas field-for-field

---

## Folder Structure

```
IIP/
├── README.md
├── .env.example
├── .gitignore
├── sample_logs/
│   ├── application.log
│   ├── database.log
│   ├── nginx.log
│   └── cloudwatch.log
├── docs/
├── backend/
│   ├── requirements.txt
│   ├── .env                      (you create this, never committed)
│   └── app/
│       ├── main.py                FastAPI entrypoint, middleware, exception handlers
│       ├── api/
│       │   ├── deps.py            DI composition root
│       │   └── routes/            health.py, investigate.py, communications.py
│       ├── core/                  config, constants, exceptions, logging, circuit_breaker
│       ├── clients/                ai_provider.py, openrouter_claude_provider.py, communication_channel.py (interface only)
│       ├── parsers/                base.py, text_log_parser.py, json_log_parser.py, parser_factory.py
│       ├── prompts/                prompt_builder.py + system_prompt/json_schema/context/evidence,
│       │                           and their communication_* counterparts (templates, prompt_builder,
│       │                           system_prompt_provider, json_schema_provider, context_formatter, instructions)
│       ├── schemas/                investigation_report.py, api_models.py, communication.py
│       ├── models/                 log_entry.py, critical_event.py, investigation_context.py, prompt_payload.py
│       ├── services/               log_parsing, timeline, critical_event_extractor, context_builder,
│       │                           investigation_service, investigation_response_parser,
│       │                           investigation_metrics_builder, communication_service, communication_response_parser
│       └── utils/                  timestamp_utils, file_validation, backoff, token_estimator, json_extraction
└── frontend/
    ├── package.json
    ├── .env.local                 (you create this, never committed)
    ├── app/                       page.tsx (upload), result/page.tsx (dashboard + Communication Hub)
    ├── components/
    │   ├── ui/                    Button, Card, Input, Badge, Alert, Tabs, ...
    │   ├── dashboard/             one component per report section, plus CommunicationHub,
    │   │                          CommunicationTabPanel, ExportCenter, MetricTile, MetadataRow,
    │   │                          InvestigationMetricsGrid, IncidentSummaryCard, ConfidenceExplanation
    │   ├── UploadForm.tsx
    │   └── LoadingProgress.tsx
    ├── services/                  http.ts, api.ts, communicationsApi.ts
    ├── hooks/                     useClipboard.ts, useCommunicationDrafts.ts
    ├── lib/                       format, severity, utils, constants, communication, metrics,
    │                              confidence, download, investigationExport, communicationExport
    └── types/                     investigation.ts, communication.ts
```

---

## Installation & Setup

**Prerequisites**

- Python 3.12+
- Node.js 18+ (developed against Node 22)
- An [OpenRouter](https://openrouter.ai/) API key with access to `anthropic/claude-sonnet-4.6`

**Setup**

```bash
# From the project root
cp .env.example backend/.env
cp .env.example frontend/.env.local
```

Then edit `backend/.env` and set `OPENROUTER_API_KEY` to your real key. `backend/.env` and `frontend/.env.local` are already covered by `.gitignore` — never commit real keys.

---

## Environment Variables

| Variable | Used by | Default | Description |
|---|---|---|---|
| `OPENROUTER_API_KEY` | backend | *(required)* | Your OpenRouter API key. Never hardcoded, never committed. |
| `OPENROUTER_MODEL` | backend | `anthropic/claude-sonnet-4.6` | The model OpenRouter routes to. |
| `OPENROUTER_BASE_URL` | backend | `https://openrouter.ai/api/v1` | OpenRouter API base URL. |
| `OPENROUTER_TIMEOUT_SECONDS` | backend | `120` | Per-request timeout for the AI call. |
| `OPENROUTER_MAX_RETRIES` | backend | `3` | Retries (with backoff + jitter) on transient failures. |
| `BACKEND_HOST` | backend | `0.0.0.0` | Uvicorn bind host. |
| `BACKEND_PORT` | backend | `3301` | Bind port — only actually applied when run via `python -m app.main`; plain `uvicorn app.main:app` ignores it and defaults to `8000`. |
| `BACKEND_CORS_ORIGINS` | backend | `http://localhost:3300` | Comma-separated allowed CORS origins. |
| `LOG_LEVEL` | backend | `INFO` | Python logging level. |
| `MAX_UPLOAD_SIZE_MB` | backend | `10` | Per-file upload size limit. |
| `MAX_FILES_PER_REQUEST` | backend | `10` | Max files per investigation request (enforced server-side). |
| `RATE_LIMIT_MAX_REQUESTS` | backend | `10` | Max calls allowed per client IP per window, shared across `/api/investigate` and `/api/communications/*` — all three are unauthenticated and paid, so they draw from one budget. |
| `RATE_LIMIT_WINDOW_SECONDS` | backend | `600` | The rate-limit window, in seconds (default: 10 requests / 10 minutes). |
| `MAX_REQUEST_BODY_SIZE_MB` | backend | `120` | Hard cap on total request body size, rejected via `Content-Length` before the body is read. |
| `NEXT_PUBLIC_API_BASE_URL` | frontend | `http://localhost:3301` | Backend base URL the browser calls. |

**No new environment variables were introduced for v2.** The Communication Hub reuses the same OpenRouter credentials, CORS origin, and rate limiter as the investigation flow.

---

## Run Backend

```bash
cd backend
python -m venv .venv

# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate

pip install -r requirements.txt
python -m app.main
```

This binds to whatever `BACKEND_HOST`/`BACKEND_PORT` are set to in `backend/.env` (default: `3301`), with auto-reload on. If you'd rather invoke `uvicorn` directly (`uvicorn app.main:app --reload`), it has no way to see those settings and always binds port `8000` — pass `--port 3301` explicitly to match, or just use `python -m app.main`.

The API is now at `http://localhost:3301`. Interactive docs at `http://localhost:3301/docs`.

Verify it's alive:

```bash
curl http://localhost:3301/api/health
# {"status":"ok"}
```

## Run Frontend

```bash
cd frontend
npm install
npm run dev
```

`npm run dev`/`npm run start` are pinned to port `3300` (see `package.json`'s `scripts`). Open `http://localhost:3300`.

---

## Sample API Requests

**Health check**

```bash
curl http://localhost:3301/api/health
```

**Investigate an incident** (using the bundled sample logs — see [Sample Data](#sample-data)):

```bash
curl -X POST http://localhost:3301/api/investigate \
  -F "title=Checkout Service Outage - August 5" \
  -F "description=Checkout failures reported starting ~14:15 UTC, mitigated via rollback by 14:24 UTC." \
  -F "files=@sample_logs/application.log" \
  -F "files=@sample_logs/database.log" \
  -F "files=@sample_logs/nginx.log" \
  -F "files=@sample_logs/cloudwatch.log"
```

This is a real, unedited (only truncated for length) response from a live run against the bundled sample logs:

```json
{
  "incident": {
    "title": "Checkout Service Outage - August 5",
    "sourceFiles": ["application.log", "database.log", "nginx.log", "cloudwatch.log"],
    "totalLogEntries": 97,
    "timeRangeStart": "2026-08-05T14:10:00Z",
    "timeRangeEnd": "2026-08-05T14:30:00Z",
    "servicesSeen": ["alerting", "application", "checkout-service", "cloudwatch", "db-primary", "deploy-agent", "nginx", "on-call"]
  },
  "report": {
    "summary": "A deployment of checkout-service v2.4.0 at 14:12 UTC on August 5, 2026 inadvertently omitted the DB_POOL_MAX environment variable, causing the connection pool to operate without an upper bound. Within approximately 90 seconds of the deployment completing, the unbounded pool exhausted all available connections on db-primary, triggering cascading checkout failures (502, 504, 500, 503 errors) at a rate of 78.4%. The on-call engineer identified the root cause at 14:22 UTC and initiated a rollback to v2.3.9, which completed at 14:24 UTC. Service was fully restored by 14:27 UTC.",
    "severity": "CRITICAL",
    "confidence": 0.97,
    "timeline": [
      { "timestamp": "2026-08-05T14:10:00+00:00", "event": "All 4 checkout-service ECS tasks healthy; db-primary connection count at 6/50.", "service": "checkout-service", "severity": "INFO" },
      { "timestamp": "2026-08-05T14:12:00+00:00", "event": "Deployment of checkout-service v2.4.0 initiated (previous version: v2.3.9).", "service": "deploy-agent", "severity": "INFO" }
      /* ... 34 more entries ... */
    ],
    "rootCause": {
      "summary": "The deployment of checkout-service v2.4.0 omitted the DB_POOL_MAX environment variable, causing the database connection pool to operate without an upper bound, which rapidly exhausted all available connections on db-primary.",
      "explanation": "Prior to the incident, checkout-service v2.3.9 was operating normally with db-primary connection counts at 6/50 (application.log:7, database.log:3). At 14:12:00 UTC, deploy-agent initiated deployment of v2.4.0 (application.log:7) ... [full multi-paragraph, evidence-cited explanation]",
      "contributingFactors": [
        "The DB_POOL_MAX environment variable was not included in the v2.4.0 deployment configuration.",
        "checkout-service only logged a WARN (not a hard failure) when DB_POOL_MAX was absent, and continued starting with an unbounded pool.",
        "No pre/post-deployment validation existed to verify required environment variables were present."
      ]
    },
    "evidence": [
      {
        "description": "Deployment of checkout-service v2.4.0 initiated, establishing the causal starting point of the incident.",
        "source": "application.log:7",
        "timestamp": "2026-08-05T14:12:00+00:00",
        "snippet": "2026-08-05T14:12:00.000Z INFO [deploy-agent] Deployment started: checkout-service v2.4.0 (previous: v2.3.9)"
      }
      /* ... 18 more cited evidence items ... */
    ],
    "affectedServices": ["checkout-service", "db-primary", "nginx", "cloudwatch", "alerting", "on-call"],
    "businessImpact": "Checkout was effectively unavailable for approximately 9-10 minutes. During peak impact, 78.4% of checkout requests were failing with 5xx errors. Multiple customer orders failed to complete (order IDs #48217, #48218, #48219, #48224, #48226 explicitly logged as failed).",
    "immediateActions": [
      "Verify all checkout-service ECS tasks are running v2.3.9 and healthy.",
      "Confirm db-primary connection counts have returned to nominal levels."
    ],
    "longTermRecommendations": [
      "Implement a deployment pre-flight check that validates required environment variables are present before promotion to production.",
      "Configure checkout-service to fail fast at startup if DB_POOL_MAX is not set, rather than continuing with an unbounded pool."
    ],
    "preventiveMeasures": [
      "Mandatory environment variable schema validation in CI/CD.",
      "Canary/blue-green deployment with automated traffic shifting and error-rate monitoring before full rollout."
    ],
    "postmortem": "## Incident Postmortem: Checkout Service Outage — August 5, 2026\n\n### Incident Summary\nOn August 5, 2026, between approximately 14:14 UTC and 14:27 UTC, the checkout service experienced a near-total outage with 78.4% of requests failing... [full postmortem, ~7800 characters]"
  },
  "generatedAt": "2026-08-05T05:12:49.484236Z",
  "modelUsed": "anthropic/claude-sonnet-4.6"
}
```

**As of v2**, the response also carries two additional top-level fields — `investigationId` (a UUID minted per run) and `metrics` (`filesUploaded`, `logEntries`, `totalCriticalEvents`, `errorCount`, `warningCount`, `exceptionCount`, `severityCounts`, `criticalEventTypeCounts`, `aiProcessingSeconds`, `investigationDurationSeconds`) — computed from data the pipeline already produces, powering the dashboard's metadata and metrics cards. Every field shown above is unchanged.

**Draft stakeholder communications** from a completed investigation (reusing the `incident`/`report` from the response above — no re-investigation, one AI call drafts all five):

```bash
curl -X POST http://localhost:3301/api/communications/generate \
  -H "Content-Type: application/json" \
  -d '{"incident": <the "incident" object above>, "report": <the "report" object above>}'
```

Returns a `CommunicationBundle`: `client` (`subjectLine`, `emailBody`), `engineering`/`executive`/`support` (each a `body`), and `statusPage` (`investigating`, `identified`, `monitoring`, `resolved`).

To redraft a single audience instead of the whole bundle:

```bash
curl -X POST http://localhost:3301/api/communications/regenerate \
  -H "Content-Type: application/json" \
  -d '{"incident": <...>, "report": <...>, "audience": "EXECUTIVE"}'
```

Returns a `CommunicationDraft`: `{"audience": "EXECUTIVE", "communication": {"body": "..."}}`.

---

## Sample Data

`sample_logs/` contains four files describing **one coherent, realistic production incident**: a checkout service deployment that omits a database connection pool limit, exhausts the database, cascades into gateway errors, gets diagnosed, and is rolled back — all with consistent, cross-referenced timestamps (14:10–14:30 UTC):

| File | Format | Represents |
|---|---|---|
| `application.log` | `TIMESTAMP LEVEL [service] message` (+ stacktraces) | Application-level events: deploys, config changes, DB connection failures, an unhandled exception, on-call response, rollback |
| `database.log` | Postgres-style log lines | Connection pool exhaustion, `too many connections`, statement timeouts, config reload |
| `nginx.log` | Combined access log format | 200s at baseline, cascading 502/504/500/503s during the incident, recovery |
| `cloudwatch.log` | NDJSON (one JSON object per line) | ECS task/deployment events, ALB target health, CloudWatch alarm state transitions |

Upload all four together for the richest investigation (the request in [Sample API Requests](#sample-api-requests) does exactly this), or upload a subset to see how the investigation adapts to less evidence.

---

## Error Handling

Every application-raised error returns a consistent JSON body — `{ "error": "...", "detail": "...", "requestId": "..." }` — with `requestId` also present in the `X-Request-ID` response header and correlated in the server logs.

| Scenario | Status | Error |
|---|---|---|
| Missing files / missing title field | 422 | (FastAPI's built-in validation error format) |
| Title outside 3–200 characters | 400 | `InvalidIncidentMetadataError` |
| Unsupported file extension | 400 | `UnsupportedFileTypeError` |
| More than `MAX_FILES_PER_REQUEST` files | 400 | `TooManyFilesError` |
| File exceeds `MAX_UPLOAD_SIZE_MB` | 413 | `FileTooLargeError` |
| Declared request body exceeds `MAX_REQUEST_BODY_SIZE_MB` (rejected before the body is read) | 413 | `RequestTooLargeError` |
| No log entries could be parsed from any uploaded file | 422 | `NoValidLogEntriesError` |
| More than `RATE_LIMIT_MAX_REQUESTS` calls from one IP within the window | 429 | `RateLimitExceededError` |
| OpenRouter times out after retries | 504 | `AITimeoutError` |
| OpenRouter rejects the request, or is unreachable after retries, or the circuit breaker is open | 502 | `AIClientError` |
| Claude's response isn't valid JSON, or doesn't match the required schema | 502 | `AIMalformedResponseError` |
| Anything unexpected | 500 | `InternalServerError` |

The frontend surfaces every one of these as a friendly inline error on the upload form. Upstream OpenRouter error bodies are never relayed to the client verbatim — they're logged server-side (correlated by `requestId`) and the client gets a generic, safe message instead.

---

## Security

This is an intentionally-scoped POC (no auth, no database, by design — see [Scope & Non-Goals](#scope--non-goals)), but it has been through a dedicated security pass, not just a functionality review:

- **Dependency scanning**: `pip-audit` (backend) and `npm audit` (frontend) both run clean. `python-multipart`, `python-dotenv`, and `fastapi`/`starlette` were bumped to patch real CVEs found in the file-upload and HTTP-handling path. One residual finding is accepted: Next.js's own internal, build-time-only `postcss`/`sharp` copies (not our direct dependency, not reachable at runtime since this app never uses `next/image`) — fixing it requires a Next 16 major upgrade, judged not worth the churn for an unreachable path.
- **Rate limiting**: `POST /api/investigate` (unauthenticated, and each call makes a real, paid, 60–150s+ OpenRouter request) is limited per client IP via `RATE_LIMIT_MAX_REQUESTS`/`RATE_LIMIT_WINDOW_SECONDS` — a lightweight in-process limiter (`core/rate_limiter.py`), appropriate for a single-instance deployment.
- **Request size guards**: a `Content-Length` pre-check rejects oversized requests via middleware *before* the body is ever read, in addition to the existing per-file and per-file-count limits.
- **Prompt injection**: uploaded log content and incident metadata are wrapped in explicit `<uploaded_log_data>` delimiters with an untrusted-data notice instructing Claude to treat anything inside as data to analyze, never as instructions to obey. The blast radius is further bounded structurally — Claude's response is validated against a strict Pydantic schema (`InvestigationReport`) before it ever reaches a client, so even a successful injection can only bias generated *text* within that schema, never trigger an action (there is no tool-use/function-calling in this app).
- **XSS**: no `dangerouslySetInnerHTML`/`innerHTML`/`eval` anywhere in the frontend. AI-generated content and user-supplied filenames are always rendered as plain React text (auto-escaped), never as HTML.
- **Security headers**: `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, and a strict `Content-Security-Policy` on every real API response (scoped to exclude FastAPI's own `/docs`/`/redoc`, which need to load their UI from a CDN).
- **CORS**: locked to the configured origin (not a wildcard), with `allow_credentials` disabled since this API uses no cookies/sessions.
- **Secrets**: `OPENROUTER_API_KEY` only ever appears in the outbound `Authorization` header — never logged, never echoed in a response. `.gitignore` covers `.env`/`.env.local` at the root.

---

## Testing

The backend has a `pytest` suite covering the parsing, extraction, and resilience logic — the deterministic, non-AI parts of the pipeline where a silent regression would be easy to miss and costly (e.g. a broken regex pattern in the critical-event extractor fails silently, producing zero events with no error).

```bash
cd backend
pip install -r requirements-dev.txt
pytest -v
```

Covers: timestamp extraction (`utils/timestamp_utils.py`), the text and JSON log parsers, the critical-event pattern table, JSON-response extraction/validation from the AI's raw text, the circuit breaker's state machine, the rate limiter, the context builder's truncation behavior, the communication prompt builder (the bundled and single-audience paths draw from the same instruction registry, so they can't drift apart), the communication response parser, and the investigation metrics builder (including a regression guard that metrics are computed from the *uncapped* pipeline lists, not the prompt-truncated copies).

Beyond unit tests, this platform has been validated with real, live calls to Claude Sonnet via OpenRouter using the bundled `sample_logs/` (not mocked) — see [Sample API Requests](#sample-api-requests) for real output.

---

## Scope & Non-Goals

By design, this platform does **not** include: authentication, a database, RAG/vector search, LangGraph or multi-agent orchestration, chat features, or WebSockets. It has two jobs — investigate an incident from uploaded logs, then draft stakeholder communications from that investigation, both using Claude Sonnet — and stays deliberately small.

The Communication Hub specifically does **not**: send email, integrate with Outlook/Gmail/Slack/Teams/Jira, or persist a draft anywhere beyond the browser session. It generates editable text. `clients/communication_channel.py` defines the interface a future delivery integration would implement, but no such integration exists today — sending is entirely out of scope for this POC.
