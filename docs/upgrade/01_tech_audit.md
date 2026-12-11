# TraceOps AI — Phase 1 Technical, Security, CI/CD & Cost Audit

**Audit Date:** December 11, 2026 | **Head Commit:** `cb1206e` (`main`) | **Live URL:** `https://traceops-ai-engine-5l2wymqnga-el.a.run.app` (`asia-south1`)  
**Scope:** Full-stack inspection of `traceops/`, `dashboard/`, `tests/`, `benchmarks/`, `web/`, `Dockerfile`, `start.sh`, `pyproject.toml`, and `.github/workflows/`.

---

## 1. Executive Triage Summary

| Domain | Health | Root Finding |
| :--- | :---: | :--- |
| **GitHub Actions CI/CD** | **FAILING (`P0`)** | Runs `48513361748` & `48513361565` (`cb1206e`) failed in pytest collection: `ModuleNotFoundError: No module named 'tests'` at `tests/agentest_eval/test_traceops_vs_agentest.py:21` because `pyproject.toml` omits `pythonpath = ["."]` when invoking bare `pytest -v`. Cloud Run deploy job is blocked/skipped. |
| **Uncommitted Local Hardening** | **DRIFT (`P0`)** | Local tree holds 3 unstaged diffs (`traceops/async_judge.py:96` & `traceops/baseline_builder.py:68` adding `config={"store": False}` to Gemini calls; `web/src/app/page.tsx` bio edit). |
| **Tier 1/2/3 Hot-Path Isolation** | **PASS (`<1 ms` / `<15 ms`)** | Pure CPU hot path in `deterministic.py` & lock-free copy-on-write `semantic_drift.py`. Zero synchronous Cloud SQL or LLM calls on the hot path. |
| **GCP Idle Cost Posture** | **PASS (`~$0/mo` idle)** | Cloud Run `--min-instances 0 --max-instances 2` scales to zero; Cloud SQL `pgvector` disabled unless `DATABASE_URL` is set. Zero idle DB burn. |
| **PII & Secret Scrubbing** | **PARTIAL (`P1`)** | `otel_exporter.py` + `circuit_breaker.py:173` scrub before OTel egress, **but** `response_payload["trace_id"]` in `circuit_breaker.py:222` and standalone `DeterministicGuard` schema error messages (`deterministic.py:92`) do not call `redact_string()`. |
| **Cloud Run Cold Start & Runtime** | **SUBOPTIMAL (`P1`)** | `start.sh` boots two sequential Python processes (`uvicorn` + `streamlit` with `0.5s` poll loop) on `1 vCPU / 1Gi` without `--cpu-boost`. |

---

## 2. Prioritized P0 / P1 / P2 Fix Matrix

| ID | Priority | File / Component | Verified Finding & Root Cause | Proposed Fix | Risk / Impact |
| :--- | :---: | :--- | :--- | :--- | :--- |
| **T-01** | **P0** | `pyproject.toml:44-47` | Missing `pythonpath = ["."]` in `[tool.pytest.ini_options]`. Bare `pytest -v` in Linux CI fails collection with `ModuleNotFoundError: No module named 'tests'`, blocking `deploy-cloud-run.yml`. | Add `pythonpath = ["."]` to `[tool.pytest.ini_options]` in `pyproject.toml`. | Unblocks CI/CD + Cloud Run canary promotion immediately. |
| **T-02** | **P0** | `traceops/async_judge.py:96`, `traceops/baseline_builder.py:68` | Uncommitted `config={"store": False}` privacy hardening on Gemini `generate_content()` calls creates working-tree drift vs `origin/main`. | Commit `config={"store": False}` (prevents Gemini API server-side prompt retention on enterprise traces). | Zero PII retention in Gemini API calls. |
| **T-03** | **P1** | `traceops/circuit_breaker.py:222`, `traceops/guards/deterministic.py:92` | `response_payload["trace_id"]` returns unredacted `current_trace_id` when caller supplies a sensitive trace ID; standalone `DeterministicGuard` schema errors embed raw Pydantic `input_value` in `v.message`. | Apply `redact_string(current_trace_id)` to `response_payload["trace_id"]`; redact `str(e)` inside `deterministic.py:92`. | Eliminates residual PII leakage path in 403/200 responses. |
| **T-04** | **P1** | `.github/workflows/deploy-cloud-run.yml:143-157`, `start.sh:14-34` | `start.sh` boots two Python runtimes sequentially (`uvicorn` + `streamlit`) on `1 vCPU` without Cloud Run `--cpu-boost`, causing multi-second cold WebSocket starts. | Add `--cpu-boost` to Cloud Run deploy flags (no idle cost with `--min-instances 0`) and shorten health poll interval (`0.2s` + `--timeout-keep-alive 5`). | Cuts Cloud Run cold-start latency without raising idle spend. |
| **T-05** | **P1** | `dashboard/app.py:26,110-158` | Unused `AsyncJudge` import + Ruff `E402`/`S110`/`S310` findings fail repo-wide `ruff check .` lint runs. | Remove unused `AsyncJudge` import, replace bare `except: pass` with `logger.debug`, validate URL schemes. | Clean `ruff check .` compliance across app + dashboard. |
| **T-06** | **P1** | `.github/workflows/ci.yml` + `deploy-cloud-run.yml` | Duplicate `verify` jobs run on every push to `main` (`48513361565` & `48513361748`), doubling GitHub Actions runner minutes. | Keep PR/branch checks in `ci.yml` (`pull_request` + `hardening/*`), let `deploy-cloud-run.yml` own `main` verification + CD. | Halves CI compute burn on every push to `main`. |
| **T-07** | **P2** | `traceops/guards/semantic_drift.py` + `baseline_builder.py` | `BaselineBuilder._save_to_pgvector()` writes centroids to Postgres, **but** `SemanticDriftScorer` lacks startup read/sync from `pgvector` when `DATABASE_URL` is configured. | Add lazy non-blocking `load_centroids_from_pgvector()` helper invoked once during FastAPI `lifespan` only when `DATABASE_URL` is set (keeping `DATABASE_URL=""` by default = `$0` Cloud SQL cost). | Closes bidirectional `pgvector` loop with `$0` idle GCP cost until AI-First credits land. |
| **T-08** | **P2** | `traceops/api.py:153-179` | `AsyncJudge` is never invoked asynchronously via FastAPI `BackgroundTasks` on `HALT`/`SUSPEND_HITL` or 10% nominal spans in proxy mode. Note: Cloud Run default CPU throttling suspends CPU after HTTP response emission, killing post-response `BackgroundTasks` unless `--no-cpu-throttling` or an external queue (Cloud Tasks/Pub/Sub) is used. | Wire non-blocking `BackgroundTasks` (with Cloud Tasks / `--no-cpu-throttling` gate) when `GEMINI_API_KEY` is non-empty and `fail_open_tier3=True`. | Activates live Tier 3 Gemini evals cleanly with `0 ms` hot-path overhead. |
| **T-09** | **P2** | `Dockerfile:6,24` | Base image `python:3.12.8-slim-bookworm` is tag-pinned rather than immutable `sha256` digest-pinned. | Pin `FROM python:3.12.8-slim-bookworm@sha256:...` after verifying current multi-arch digest on Docker Hub / Artifact Registry. | Supply-chain immutability. |

---

## 3. GCP Credit Efficiency & Architecture Verification

- **Current Cloud Run Cost Posture:** `asia-south1`, `1Gi` RAM, `1 vCPU`, `--min-instances 0`, `--max-instances 2` = **$0.00/hr idle**.
- **Cloud SQL (`pgvector`) Discipline:** Unprovisioned until Google for Startups ($2K Start / $350K AI-First) credits approve; `InMemoryTraceBreakerStore` + quantized `64-d` numpy centroids (`DEFAULT_SCENARIO_CORPUS`) serve Tier 2 in `0.0539 ms` p50 / `0.1691 ms` p95 with zero DB round-trips.
- **Hot-Path vs. Cold-Path Invariant:** Verified `0` synchronous LLM or network calls inside `DeterministicGuard`, `SemanticDriftScorer`, or `deterministic_circuit_graph`.

---

**Next Action:** Awaiting explicit **`GO`** before applying Phase 1 P0/P1 code fixes (`T-01` through `T-06`), committing, and verifying `deploy-cloud-run.yml` + live Cloud Run promotion.
