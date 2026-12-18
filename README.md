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
flowchart TD
    subgraph HotPath ["SYNCHRONOUS CPU HOT PATH (<15 ms SLO — Zero LLM Calls)"]
        A["Agent Tool Call"] --> B["Tier 1: Deterministic Structural & Loop Guard (0.0267 ms)<br/>- Exact State-Hash Loop Interception (97.3% faster than 1 ms)<br/>- USD & Token Spend Ceilings + Cyclic Tool-Call Breaking<br/>- Pydantic v2 Schema + Lexical/Regex PII & Forbidden-Action Gates"]
        B -->|Pass| C["Tier 2: Semantic Centroid Drift Guard (2.77 ms p50 / 4.73 ms p95)<br/>- Local Quantized CPU Embeddings vs Cached pgvector Centroids<br/>- ROC / Youden's J Thresholding (alpha <= 0.01) + Mahalanobis Distance"]
        B -->|Violation| D["Deterministic State Machine (SHADOW -> ENFORCE)"]
        C --> D
        D -->|SHADOW| E["ALLOW / Log Simulated USD Saved"]
        D -->|ENFORCE + Violation| F["HALT / SUSPEND_HITL (HTTP 403 / CircuitBreakerError)"]
    end

    subgraph ColdPath ["ASYNCHRONOUS COLD PATH (0 ms Hot-Path Overhead)"]
        E -.-> G["Non-Blocking OTLP Span Export -> Google Cloud Trace"]
        F -.-> G
        G --> H["Async Gemini Flash / Flash-Lite Judge<br/>5-10% Nominal + 100% Tripped Breakers"]
        H --> I["Gemini Pro Offline Golden-Baseline Synthesis & CUSUM Drift Alarms"]
        I -.->|Async Sync| C
    end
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
