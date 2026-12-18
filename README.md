# ⚡ TraceOps AI

> **Deterministic Agent Circuit-Breaker & Runtime Evals Engine**  
> *Synchronous CPU-first runtime guardrails for production AI agents (LangGraph, AutoGen, MCP)*

[![Live Cloud Run](https://img.shields.io/badge/Cloud_Run-Live_asia--south1-4285F4.svg)](https://traceops-ai-engine-5l2wymqnga-el.a.run.app/health)
[![License: Apache 2.0](https://img.shields.io/badge/License-Apache_2.0-green.svg)](https://www.apache.org/licenses/LICENSE-2.0)
[![Tests](https://img.shields.io/badge/pytest-43%2F43_passing-brightgreen.svg)](tests/)
[![Python 3.12+](https://img.shields.io/badge/python-3.12%2B-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115%2B-009688.svg)](https://fastapi.tiangolo.com/)
[![OpenTelemetry](https://img.shields.io/badge/OpenTelemetry-OTLP_Cold_Path-black.svg)](https://opentelemetry.io/)

**Live Web & Control Plane:** [`https://www.traceopsai.tech`](https://www.traceopsai.tech) | **Cloud Run API:** [`https://traceops-ai-engine-5l2wymqnga-el.a.run.app`](https://traceops-ai-engine-5l2wymqnga-el.a.run.app/health) (`asia-south1`, Mumbai) | **Security:** `security@traceopsai.tech`

---

## Core Architectural Invariant

> **"LLMs advise. The deterministic state machine decides."**

TraceOps AI is a **synchronous runtime circuit-breaker**—not a passive post-hoc observability dashboard. It sits upstream of LangSmith, Langfuse, Arize, and Splunk, enforcing deterministic `SHADOW -> ENFORCE` policy gates on every agent tool call and exporting OTLP spans asynchronously.

```mermaid
flowchart LR
    classDef edge fill:#0f172a,stroke:#38bdf8,stroke-width:1.5px,color:#f8fafc
    classDef hot fill:#064e3b,stroke:#10b981,stroke-width:2px,color:#ecfdf5
    classDef gate fill:#1e293b,stroke:#f59e0b,stroke-width:1.5px,color:#fef3c7
    classDef cold fill:#1e1b4b,stroke:#818cf8,stroke-width:1.5px,color:#eef2ff

    UI["Vercel Edge + Cloudflare<br/>www.traceopsai.tech"]:::edge --> API["Cloud Run Control Plane<br/>FastAPI v2 + SSE"]:::edge
    Agent["Production Agent<br/>LangGraph / AutoGen / MCP"]:::edge --> T1

    subgraph HotPath ["SYNCHRONOUS CPU HOT PATH (<15 ms SLO · Zero LLM Calls)"]
        direction TB
        T1["Tier 1: Structural & Loop Guard<br/>0.0267 ms · Hash Loop + USD/Token Cap + PII"]:::hot
        T2["Tier 2: Semantic Drift Guard<br/>2.77 ms p50 / 4.73 ms p95 · Cached pgvector"]:::hot
        SM{"Deterministic State Machine<br/>SHADOW -> ENFORCE"}:::gate
        T1 -->|Pass| T2
        T1 -->|Breach| SM
        T2 --> SM
        SM -->|SHADOW| Allow["ALLOW + Log $ Saved"]:::hot
        SM -->|ENFORCE| Halt["HALT / SUSPEND_HITL (403)"]:::gate
    end

    API <-->|Policy / SSE| SM

    subgraph ColdPath ["ASYNCHRONOUS COLD PATH (0 ms Hot-Path Overhead)"]
        direction TB
        OTLP["Non-Blocking OTLP Span Export<br/>Google Cloud Trace"]:::cold
        Judge["Async Gemini Flash / Flash-Lite Judge<br/>5-10% Nominal + 100% Tripped"]:::cold
        Base["Gemini Pro Golden Baselines<br/>CUSUM Drift + Cloud SQL pgvector"]:::cold
        OTLP --> Judge --> Base
    end

    Allow -.-> OTLP
    Halt -.-> OTLP
    Base -.->|Async Sync| T2
```

---

## Latency & Compute Economics

| Guardrail Tier / Baseline | Hot-Path Latency | 5-Hop Agent Chain | Speedup vs. GPU SLM | Compute / Cost Profile |
| :--- | :--- | :--- | :--- | :--- |
| **TraceOps Tier 1 (Structural & Loop)** | **`0.0267 ms`** | `~0.13 ms` | `97.3%` faster than `1 ms` target | In-process CPU (`$0` GPU) |
| **TraceOps Tier 2 (Cached `pgvector` Drift)** | **`2.77 ms` p50 / `4.73 ms` p95** | **`23.65 ms`** cumulative | **`32.14x` faster** (`68.4%` under `<15 ms` SLO) | CPU + Cloud SQL `pgvector` cache |
| **GPU SLM Baseline (Llama Guard / ShieldGemma)** | `152 ms` | `760 ms` cumulative | `1.0x` (Baseline) | Dedicated GPU inference |
| **Inline Frontier LLM-as-Judge** | `> 200 ms` | `> 1,000 ms` | `< 0.76x` | Per-call frontier token cost |

---

## `SHADOW -> ENFORCE` Rollout & Quickstart

```bash
git clone https://github.com/yashh-stack/traceops-ai.git
cd traceops-ai
pip install -e .
```

```python
from traceops import guard, CircuitBreakerError

# 1. Start in SHADOW (zero-risk ROI & loop audit)
# 2. Flip to ENFORCE to halt rogue tool calls mid-flight
@guard(mode="shadow", max_cost_usd=0.50, scenario="incident_triage")
def fetch_pod_logs(pod: str) -> str:
    return f"logs:{pod}"
```

### Local Docker / FastAPI Quickstart

```bash
docker build -t traceops-ai:local .
docker run -p 8080:8080 -e TRACEOPS_MODE=enforce traceops-ai:local
```

### Live Cloud Run `curl` Smoke Tests

```bash
# Health check
curl -sS https://traceops-ai-engine-5l2wymqnga-el.a.run.app/health

# Evaluate an agent step (ENFORCE mode)
curl -sS -X POST https://traceops-ai-engine-5l2wymqnga-el.a.run.app/v1/evaluate-step \
  -H "Content-Type: application/json" \
  -d '{"trace_id":"smoke-001","tool_name":"refund_user","args":{"amount":25},"estimated_cost_usd":0.01}'
```

---

## CI/CD & Keyless Cloud Run Deployment (OIDC)

Every push to `main` runs [`.github/workflows/deploy-cloud-run.yml`](.github/workflows/deploy-cloud-run.yml):
1. **`verify` job:** Runs `ruff`, `mypy`, `pytest -v` (`43/43` passing, including `tests/test_repo_hygiene.py`), and Next.js build checks (`web/`).
2. **`deploy-cloud-run` job:** Authenticates via keyless **GCP OIDC Workload Identity Federation** (zero static JSON keys), builds the multi-stage non-root `python:3.12.8-slim-bookworm` container, deploys to `asia-south1` (`--min-instances 0`, `--cpu-boost`, `--concurrency 80`), and smoke-tests `/health` and `/v1/summary`.
