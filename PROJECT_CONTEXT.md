# TraceOps AI — Project Context & Invariants

> **Repository**: `traceops-ai` (`main` @ `dcbbc08`)
> **Scope**: Commercial startup project — **strictly isolated** from `traceops-sre-engine` (Google Cloud AI Builder Cup 2026).

## 1. Core Architectural Doctrine
- *"LLMs advise; the deterministic state machine decides."*
- **Hot-Path**: Synchronous deterministic validation & policy routing (`traceops/state_machine.py`, `traceops/api.py` v2 control-plane SSE/policy/simulate endpoints).
- **Cold-Path**: Async OTel spans & out-of-band LLM-as-a-judge telemetry.

## 2. Ground-Truth Deployment & Benchmarks
- **Backend**: `https://traceops-ai-engine-5l2wymqnga-el.a.run.app` (`asia-south1`, `--min-instances 0`, `--cpu-boost`, `$0/hr` idle)
- **Frontend**: `web/src/app/console/` (Next.js, `web/vercel.json`)
- **Verified Linux CI Benchmarks**:
  - Tier-1 catch: `0.0134 ms`
  - Tier-2 drift: `0.91 ms` p50 / `0.998 ms` p95 (`152.33x` faster than `152 ms` GPU SLM baseline)
  - Test Suite: `43/43` pytest passing, zero personal PII in tracked files (`tests/test_repo_hygiene.py` active)

## 3. Upgrade Playbooks (`docs/upgrade/`)
- `docs/upgrade/01_tech_audit.md` — Present
- `docs/upgrade/02_ui_ux_plan.md` — Present
- `docs/upgrade/03_pmf_gtm_playbook.md` — Present
- `docs/upgrade/04_fundraise_cofounder_plan.md` — Pending (Phase 4)
