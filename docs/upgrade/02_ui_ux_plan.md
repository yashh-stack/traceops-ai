# Phase 2 Execution Plan — TraceOps AI UI/UX & Developer Experience (DX) Overhaul

**Status:** `PLAN READY — AWAITING GO`  
**Repo:** `/workspace/traceops-ai` (`main` @ `8998538`)  
**Live Engine:** `https://traceops-ai-engine-5l2wymqnga-el.a.run.app` (`asia-south1`, `1Gi` RAM, `--min-instances 0`, `--cpu-boost`)  
**Bio Copy Policy:** `web/src/app/page.tsx:377` uses neutral product copy (`TraceOps AI · Deterministic Runtime Circuit-Breaker · Apache 2.0`).

---

## 1. Dual-Frontend Architecture Decision (`dashboard/app.py` vs. `web/`)

### 1.1 Empirical Diagnosis of Current Footprint
1. **Cloud Run Port & Process Split (`start.sh`, `Dockerfile`):**
   - `start.sh` currently boots `uvicorn traceops.api:app` on private `127.0.0.1:8000` and exposes `streamlit run dashboard/app.py` on public `$PORT` (`8080`).
   - `Dockerfile` `HEALTHCHECK` targets `http://localhost:8080/_stcore/health`.
   - **Critical Blocker:** Because FastAPI is bound to `127.0.0.1:8000` inside the container, `web/` (hosted on Vercel) **cannot reach `/health`, `/v1/evaluate-step`, or any telemetry endpoint on Cloud Run**.
2. **Memory & Cold-Start Overhead (`1Gi` Cloud Run Ceiling):**
   - Running Streamlit (`~300–450 MB` RSS with Tornado, Pandas/PyArrow, and per-session `st.session_state`) alongside `uvicorn` inside a single `1Gi` container wastes ~40% of available RAM and slows cold starts.
3. **UX & Latency Friction in `dashboard/app.py` (440 lines):**
   - Every interaction triggers `st.rerun()`, which re-executes the entire Python script top-to-bottom and fires a synchronous `httpx.get(f"{FASTAPI_URL}/health", timeout=0.8)` on every UI click.
   - If FastAPI health check times out, `dashboard/app.py` silently falls back to an in-process `CircuitBreaker` in `st.session_state`, creating split-brain telemetry state between the UI and API proxy.
   - No live push channel (SSE/WebSocket): external SDK traffic to `/v1/evaluate-step` never appears in the dashboard without manual page refreshes.
4. **CORS & Method Gaps (`traceops/config.py`, `traceops/api.py`):**
   - `cors_origins` in `TraceOpsSettings` only lists `http://localhost:8501`, `http://127.0.0.1:8501`, and `https://traceops-ai.streamlit.app`.
   - `CORSMiddleware` in `traceops/api.py:77` restricts `allow_methods=["GET", "POST"]` (blocks `PATCH` for policy updates).

### 1.2 Prescribed Role Split (`$0` Idle Burn)
| Surface | Host & Cost | Role | Technical Mechanism |
| :--- | :--- | :--- | :--- |
| **`web/` (Next.js 15 App Router)** | Vercel (`$0` Hobby/Static Export) | **Primary Investor & Customer Control Plane + Landing/Quickstart** (`/` + `/console`) | Static export (`output: "export"`) talking directly to Cloud Run over HTTPS `fetch` + `EventSource` (SSE). Zero Vercel serverless function burn. |
| **`traceops/api.py` (FastAPI)** | Cloud Run (`$0/hr` idle, `1Gi` RAM) | **Public Deterministic Engine & Telemetry API** | Bind `uvicorn` directly to `0.0.0.0:${PORT:-8080}` in `start.sh`. Expose `/health`, `/v1/evaluate-step`, `/v1/events/stream` (SSE), `/v1/summary`, `/v1/policy`, `/v1/simulate-attack`. |
| **`dashboard/app.py` (Streamlit)** | Local dev only (`[project.optional-dependencies] dashboard`) | **Deprecated from Cloud Run hot container** | Remove Streamlit startup from `start.sh` & `Dockerfile` runner (reclaims ~350–450 MB RAM, cuts cold-start time, removes `st.rerun()`). Keep `dashboard/app.py` in repo for local offline debugging if desired. |

---

## 2. Four Core Jobs-To-Be-Done (<30-Second Value Comprehension)

### Aesthetic Direction (`frontend-design` + `web/` continuity)
- **Palette:** Base `#09090b` (`zinc-950`), elevated surface `#18181b` (`zinc-900`), hairline border `#27272a` (`zinc-800`), primary signal `#34d399` (`emerald-400` / `ALLOW`), warning `#fbbf24` (`amber-400` / `WARN` / `SHADOW`), halt `#f43f5e` (`rose-500` / `HALT` / `SUSPEND_HITL`).
- **Typography:** `Inter` (`--font-sans`) for prose/controls + `JetBrains Mono` (`--font-mono`) for latency, trace IDs, USD figures, and SDK snippets.
- **Layout:** Asymmetric 2-column Control Plane (`/console`) with sticky live-health topbar; no generic SaaS drop-shadows or gradient washes; motion only on live SSE event insertion and policy state transitions.

### Job 1 — 2-Minute Quickstart & Live Health
- **UI Components:**
  - Persistent topbar connection pill polling `GET /health` every 15s (and on mount): displays `CONNECTED · <rtt> ms · <mode> · <active_trace_contexts> traces` or actionable `ENGINE OFFLINE — Retry` state.
  - Compact 2-tab Quickstart drawer/panel (`pip install traceops-ai` + 5-line `@traceops_guard` / `CircuitBreaker` Python snippet with 1-click copy via `CopyCommand`).
- **Value Comprehension (<10s):** Visitor immediately sees the live Cloud Run engine is up, sub-15ms SLO is active, and can copy-paste integration in one click.

### Job 2 — Live Circuit-Breaker Event Feed (SSE)
- **UI Components:**
  - `EventSource` client subscribed to `GET /v1/events/stream` with automatic exponential-backoff reconnect (`1s -> 2s -> 5s`) and connection status badge (`LIVE SSE` / `RECONNECTING`).
  - Streaming feed rows (capped at 50 in DOM to keep memory flat) showing:
    - Timestamp, redacted `trace_id` (8-char prefix + copy), `tool_name`
    - Decision badge (`ALLOW`, `WARN`, `SUSPEND_HITL`, `HALT`) + Tier badge (`Tier 1: <rule>` vs `Tier 2: drift=<score>`)
    - Exact `latency_ms` against a `15.0 ms` SLO bar
    - `estimated_usd_saved` delta
  - **Interactive Demo Controls:** 1-click **"Trigger Rogue Agent Loop"** button (`POST /v1/simulate-attack` with `scenario="runaway_loop"`), plus `"Normal Refund"`, `"Unauthorized Tool"`, and `"High-Stakes HITL ($2,500)"` presets.
  - **Empty/Error States:** Clean actionable empty state ("No live events yet — click Trigger Rogue Agent Loop or send a step to `/v1/evaluate-step`") and explicit error banner if CORS/network fails.

### Job 3 — 1-Click `SHADOW -> ENFORCE` Policy Toggle & Counterfactual ROI
- **UI Components:**
  - Mode segmented switch (`SHADOW` vs `ENFORCE`) backed by `PATCH /v1/policy`.
  - Counterfactual ROI banner populated from `GET /v1/summary`:
    - *"Shadow Mode caught `{shadow_caught_count}` violations and would have saved `${total_simulated_usd_saved.toFixed(2)}`"*
  - When `TRACEOPS_ENV=production` requires `X-TraceOps-Admin-Key`, provide a clean inline `"Unlock Admin Controls"` key input stored only in `sessionStorage` (never `localStorage` or URL params), with clear `401`/`503` feedback if missing or invalid.

### Job 4 — Visual Drift & Budget Calibration Panel
- **UI Components:**
  - Interactive range sliders bound to `PATCH /v1/policy` (debounced or explicit **"Apply Policy"** CTA):
    - `drift_threshold` (`0.10 – 0.95`, default `0.55`, step `0.01`)
    - `warn_threshold` (`0.05 – 0.90`, default `0.40`, step `0.01`, constrained `< drift_threshold`)
    - `max_cost_usd` (`$0.05 – $10.00`, default `$0.50`)
    - `max_tokens` (`1,000 – 100,000`, default `25,000`)
    - `max_identical_calls` (`2 – 10`, default `3`)
  - Live deterministic tradeoff preview bar (SVG/CSS) showing `FPR (alpha <= 0.01)` safety zone vs catch-rate sensitivity as thresholds move, plus validation preventing `warn_threshold >= drift_threshold`.

---

## 3. Backend API & Telemetry Contract Check (`traceops/api.py`, `traceops/config.py`, `traceops/storage.py`)

### 3.1 Existing Endpoints (Verified)
- `GET /health` -> `{status, service, engine, mode, hot_path_budget_ms, active_trace_contexts}`
- `POST /v1/evaluate-step` -> `EvaluateStepResponse` (or HTTP `403` `CIRCUIT_BREAKER_HALT` in `enforce` mode)
- `GET /v1/spans` -> Admin-gated OTel ring buffer (`TraceOpsOtelEmitter.get_recent_spans`)
- `POST /v1/mode` -> Admin-gated global mode toggle
- `POST /v1/reset` -> Admin-gated state + OTel ring buffer reset

### 3.2 Required Additions & Fixes (In-Memory, `$0` Cloud SQL Cost, Strict `redact_payload()`)
1. **CORS & Methods (`traceops/config.py`, `traceops/api.py`):**
   - Update `cors_origins` default to include `"https://traceops.ai"`, `"https://www.traceops.ai"`, `"http://localhost:3000"`, `"http://127.0.0.1:3000"`. Add `allow_origin_regex=r"https://traceops-ai.*\.vercel\.app"` if preview deployments are used.
   - Update `allow_methods=["GET", "POST", "PATCH", "OPTIONS"]`.
2. **Event Ring Buffer & SSE Broadcaster (`traceops/api.py` or `traceops/events.py`):**
   - Add bounded `collections.deque(maxlen=200)` storing `redact_payload()`-scrubbed decision records from `evaluate_step()` (both `200` and `403` `CircuitBreakerError` outcomes) + thread-safe `asyncio.Queue` subscriber set (capped at e.g. 50 concurrent SSE clients to protect `1Gi` RAM).
   - **`GET /v1/events/stream`** (`StreamingResponse`, `media_type="text/event-stream"`):
     - Sends last 15 buffered events on connect (`event: step`), then streams live events in real time with `: keepalive\n\n` every 15s.
     - Zero PII: every payload passes through `redact_payload()` before broadcast.
3. **`GET /v1/summary` (Public Read-Only Telemetry):**
   - Returns `{mode, policy: {max_identical_calls, max_cost_usd, max_tokens, drift_threshold, warn_threshold}, totals: {evaluated, allowed, warned, suspended_hitl, halted, shadow_caught, total_simulated_usd_saved}, latency_ms: {p50, p95}, active_trace_contexts}`.
   - Computed in O(N) over the bounded `maxlen=200` ring buffer (`<0.2 ms`, `$0` DB cost).
4. **`PATCH /v1/policy` (Admin-Gated Policy & Mode Update):**
   - Pydantic V2 `PolicyUpdateRequest` (`mode`, `drift_threshold`, `warn_threshold`, `max_cost_usd`, `max_tokens`, `max_identical_calls`, with `model_validator` enforcing `warn_threshold < drift_threshold`).
   - Protected by `_require_admin(x_traceops_admin_key)` (fail-closed in production).
   - Updates `local_store` defaults and all active cached `CircuitBreaker` instances atomically (add `update_policy(...)` method to `BaseTraceBreakerStore` / `InMemoryTraceBreakerStore`).
5. **`POST /v1/simulate-attack` (Public Rate-Limited Sandbox Trigger):**
   - Accepts `{scenario: Literal["normal_refund", "runaway_loop", "unauthorized_tool", "high_stakes_hitl"]}`.
   - Runs against an isolated `sim-<uuid4[:8]>` `trace_id` through `local_store.get_breaker(...)` so it never pollutes production `default` trace state, emits to the SSE stream, and returns the resulting step summary (including `403`-caught `HALT` metadata as `200` JSON with `halted: true` so the browser UI receives clean structured telemetry).

---

## 4. Prioritized UI/UX Implementation Matrix (`U-01` to `U-06`)

| ID | Priority | Scope | Exact Files to Create / Modify | Key Acceptance Criteria & Verification |
| :--- | :--- | :--- | :--- | :--- |
| **`U-01`** | **P0** | **Cloud Run Single-Process Entrypoint & CORS** | `start.sh`, `Dockerfile`, `traceops/config.py`, `traceops/api.py` | `uvicorn` binds `0.0.0.0:${PORT:-8080}`; `HEALTHCHECK` hits `/health`; `cors_origins` includes `traceops.ai` + `localhost:3000`; `PATCH` allowed. `pytest` + `ruff` + `mypy` pass. |
| **`U-02`** | **P0** | **Backend SSE, Summary, Policy & Simulator Endpoints** | `traceops/storage.py`, `traceops/api.py`, `tests/test_api_v2.py` | `GET /v1/events/stream`, `GET /v1/summary`, `PATCH /v1/policy` (admin-gated), `POST /v1/simulate-attack` implemented with `redact_payload()` and bounded queues. `pytest` verifies SSE stream, `401`/`503` admin fail-closed, and `<15 ms` hot-path unaffected. |
| **`U-03`** | **P0** | **Control Plane Route & Live Health + Quickstart (`Job 1`)** | `web/src/lib/api.ts`, `web/src/app/console/page.tsx`, `web/src/components/QuickstartPanel.tsx`, `web/src/app/page.tsx` (preserve line 377 bio!) | `/console` route renders live `/health` indicator (`CONNECTED` + RTT ms), 5-line SDK quickstart with copy button, and clean navigation link from `/` ("Open Control Plane" -> `/console`). |
| **`U-04`** | **P0** | **Live SSE Event Feed & Rogue Loop Simulator (`Job 2`)** | `web/src/components/LiveEventFeed.tsx`, `web/src/app/console/page.tsx` | `EventSource` connects to `/v1/events/stream`, renders real-time `ALLOW`/`WARN`/`SUSPEND_HITL`/`HALT` badges, `Tier 1`/`Tier 2` tags, `latency_ms` SLO bar, and "Trigger Rogue Agent Loop" button. Handles empty/reconnecting/error states cleanly. |
| **`U-05`** | **P1** | **`SHADOW -> ENFORCE` Toggle & Calibration Sliders (`Jobs 3 & 4`)** | `web/src/components/PolicyControlPanel.tsx`, `web/src/components/CalibrationSliders.tsx` | Displays counterfactual Shadow ROI from `/v1/summary`, 1-click mode toggle, `sessionStorage` admin key unlock, and validated drift/budget sliders (`warn < drift`) wired to `PATCH /v1/policy`. |
| **`U-06`** | **P1** | **Responsive Polish & Playwright Smoke Suite** | `web/tests/console.spec.ts` (or `playwright` smoke script), `web/package.json` | Desktop (`1440x900`) & mobile (`375x812`) zero-overflow check; `npm run build` (`next build` static export) succeeds; Playwright verifies `/` bio intact, `/console` loads, simulator triggers SSE row, and mode toggle updates state. |

---

**Next Step:** Reply **`GO`** to begin `U-01` -> `U-02` (backend & Cloud Run entrypoint) followed by `U-03` -> `U-06` (`web/` Control Plane + Playwright verification).
