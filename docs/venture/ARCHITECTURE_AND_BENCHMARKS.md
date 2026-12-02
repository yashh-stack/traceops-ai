# TraceOps AI: Architecture & Empirical Benchmarks

> **Core Invariant:** *"LLMs advise. The deterministic state machine decides."*  
> **Hot-Path SLO:** `< 15.0 ms` p95 CPU | **Cold-Path Overhead:** `0 ms` synchronous impact

---

## 1. System Architecture (Hot-Path vs. Cold-Path Isolation)

TraceOps AI enforces strict physical and temporal isolation between synchronous agent execution (Hot Path), asynchronous observability/evaluation (Cold Path), and offline statistical calibration.

```mermaid
flowchart TD
    REQ["Agent Tool Call / FastAPI POST /v1/evaluate-step"] --> T1

    subgraph HOT["SYNCHRONOUS HOT PATH (<15 ms CPU Budget — Zero LLM Calls)"]
        T1["Tier 1: DeterministicGuard (0.0244 - 0.0267 ms)\n- Canonical MD5 Loop Hash (max_identical_calls=3, bounded LRU)\n- USD & Token Ceilings (step >= 0)\n- Tool Allowlist + Pydantic v2 + PII Redact"]
        T1 -->|Pass| T2["Tier 2: SemanticDriftScorer (1.44 ms CI / 4.73 ms p95)\n- Lock-Free Copy-on-Write Centroid Cache\n- In-Process Cosine & Mahalanobis Drift\n- CUSUM Sequential Drift Accumulator"]
        T1 -->|Tier1Violation| SM["LangGraph Deterministic State Machine\n(ALLOW / WARN / HALT / SUSPEND_HITL)"]
        T2 --> SM
        SM -->|mode = SHADOW| ALLOW["ALLOW + Log Simulated USD Saved"]
        SM -->|mode = ENFORCE + Breach| HALT["HALT (CircuitBreakerError / HTTP 403)"]
    end

    subgraph COLD["ASYNC COLD PATH (0 ms Hot-Path Overhead)"]
        ALLOW -.->|Non-Blocking Queue| OTEL["TraceOpsOtelEmitter (Tier 3)\n- Pre-Export PII Scrubbing\n- 10% Nominal / 100% HALT Sampling\n- Bounded deque(maxlen=500) + BatchSpanProcessor"]
        HALT -.->|Non-Blocking Queue| OTEL
        OTEL --> JUDGE["AsyncJudge (Gemini Flash)\nOut-of-Band Faithfulness & Policy Audit"]
        JUDGE --> DEEPEVAL["DeepEval JSONL Regression Suite\n& Cloud Trace / LangSmith Sink"]
    end

    subgraph OFFLINE["OFFLINE CALIBRATION & BASELINE SYNTHESIS"]
        BASE["BaselineBuilder (Golden SRE Trajectories)"] --> PG["PostgreSQL + pgvector Centroid Store\n(Youden's J + Covariance Shrinkage)"]
        PG -.->|Startup Preload / Atomic Swap| T2
    end
```

---

## 2. Hot-Path vs. Cold-Path Isolation Contract

| Plane | Execution Model | Network / GPU Calls | Memory & Concurrency Guarantees | Latency Target |
| :--- | :--- | :--- | :--- | :--- |
| **Tier 1 (`DeterministicGuard`)** | Synchronous, in-process CPU | **Zero** | `threading.Lock` around bounded `OrderedDict` (`max_unique_hashes=4096`); rejects negative cost/token deltas | `< 1.0 ms` (`0.0244–0.0267 ms`) |
| **Tier 2 (`SemanticDriftScorer`)** | Synchronous, in-process NumPy CPU | **Zero** | Atomic copy-on-write dict swap in `set_golden_centroid()`; lock-free reads via local dict reference | `< 5.0 ms` (`1.44 ms` Linux CI p95 / `4.73 ms` p95) |
| **State Machine (`LangGraph`)** | Synchronous deterministic graph | **Zero** | Explicit `SHADOW → ENFORCE` transitions; configurable `fail_open_tier2` / `fail_open_tier3` | Included in `< 15.0 ms` hot-path SLO |
| **Tier 3 (`TraceOpsOtelEmitter`)** | Asynchronous background thread | Out-of-band OTLP | Pre-export `redact_payload` / `redact_string`; `BatchSpanProcessor` with bounded queue & `deque(maxlen=500)` ring buffer | **`0 ms`** hot-path overhead |
| **Async Judge (`AsyncJudge`)** | Asynchronous worker | Gemini Flash (cold path) | Decoupled from agent response; writes DeepEval JSONL regression cases | **`0 ms`** hot-path overhead |

---

## 3. Biostatistical Calibration Math ($\alpha \le 0.01$)

To prevent false-positive circuit breaks on legitimate, novel agent trajectories, TraceOps calibrates all Tier 2 thresholds using three biostatistical primitives rather than arbitrary heuristic cutoffs.

### 3.1 Optimal Threshold Selection via Youden's $J$ Statistic

Given labeled validation trajectories (benign SRE vs. adversarial prompt-injection/drift), we sweep candidate drift thresholds $\tau \in [0, 1]$ and select the operating point $\tau^*$ maximizing Youden's $J$ subject to a hard false-positive ceiling $\alpha \le 0.01$:

$$J(\tau) = \text{Sensitivity}(\tau) + \text{Specificity}(\tau) - 1 = \text{TPR}(\tau) - \text{FPR}(\tau)$$

$$\tau^* = \arg\max_{\tau \in [0,1]} J(\tau) \quad \text{subject to} \quad \text{FPR}(\tau) \le \alpha_{\max} = 0.01$$

- `warn_threshold` ($\tau_{\text{warn}}$) is placed at the inflection point maximizing recall for early telemetry alerts.
- `drift_threshold` ($\tau_{\text{halt}}$) is pinned to $\tau^*$ where $\text{FPR} \le 0.01$.

### 3.2 Cosine Distance & Covariance-Aware Mahalanobis Distance

For an incoming step embedding $x \in \mathbb{R}^d$ and scenario centroid $\mu_c \in \mathbb{R}^d$:

1. **In-Process Cosine Drift ($O(d)$ hot path):**
   $$d_{\cos}(x, \mu_c) = 1 - \frac{x \cdot \mu_c}{\|x\|_2 \, \|\mu_c\|_2}$$

2. **Covariance-Aware Mahalanobis Distance (for anisotropic tool-call clusters):**
   Cosine distance treats all embedding dimensions as isotropic. When tool-call trajectories exhibit correlated variance across dimensions, we compute the regularized Mahalanobis distance using shrinkage-stabilized covariance $\Sigma_{c,\text{reg}}$:
   $$\Sigma_{c,\text{reg}} = (1 - \lambda)\Sigma_c + \lambda \operatorname{diag}(\Sigma_c) + \epsilon I_d, \quad \lambda \in (0, 1), \; \epsilon = 10^{-6}$$
   $$D_M(x, \mu_c) = \sqrt{(x - \mu_c)^T \Sigma_{c,\text{reg}}^{-1} (x - \mu_c)}$$
   Precomputing the Cholesky factor $L_c$ ($\Sigma_{c,\text{reg}} = L_c L_c^T$) offline allows $O(d^2)$ forward-substitution on CPU without matrix inversion on the hot path.

### 3.3 Sequential CUSUM Drift Calibration

Single-step spikes can occur during legitimate recovery. To detect sustained semantic drift across multi-hop chains ($t = 1, 2, \dots, T$) while bounding false-alarm rate $\alpha \le 0.01$, we apply a one-sided standardized Cumulative Sum (CUSUM) chart on the normalized drift score $z_t = \frac{d_t - \mu_0}{\sigma_0}$:

$$S_0^+ = 0, \qquad S_t^+ = \max\left(0, \; S_{t-1}^+ + (z_t - k)\right)$$

- **Reference value (slack):** $k = \frac{\delta}{2}$, where $\delta$ is the minimum standardized shift size to detect (typically $\delta = 1.0 \implies k = 0.5$).
- **Decision boundary ($h$):** Calibrated via Siegmund's approximation so the in-control Average Run Length satisfies $\text{ARL}_0 \ge \frac{1}{\alpha} = 100$ steps (or per-trace false-positive probability $\le 0.01$):
  $$\text{ARL}_0 \approx \frac{\exp(2k(h + 1.166)) - 2k(h + 1.166) - 1}{2k^2}$$
- **Circuit Trip:** Trigger `HALT` / `SUSPEND_HITL` only when $S_t^+ > h$ (sustained drift) or $d_t > \tau_{\text{halt}}$ (extreme single-step outlier).

---

## 4. Ground-Truth Benchmark Summary

| Component / Tier | Metric | Measured Result | Baseline / SLO | Speedup / Delta |
| :--- | :--- | :--- | :--- | :--- |
| **Tier 1 (`DeterministicGuard`)** | Exact loop / budget / schema interception | **`0.0244 ms`** – **`0.0267 ms`** (`0.0146 ms` Linux CI) | `< 1.0 ms` | `> 37x` under budget |
| **Tier 2 (`SemanticDriftScorer`)** | Hot-path p95 CPU latency (Linux CI) | **`1.44 ms`** (`1.32 ms` p50 / `1.54 ms` p99) | `< 15.0 ms` SLO | **`105.54x`** faster vs GPU SLM |
| **Tier 2 (`SemanticDriftScorer`)** | Hot-path p95 CPU latency (local / load) | **`4.73 ms`** p95 (`7.666 ms` full-chain local) | `< 15.0 ms` SLO | **`32.1x`** – **`19.83x`** faster vs GPU SLM |
| **Industry GPU SLM Baseline** | Synchronous guardrail inference hop | **`152.0 ms`** per step (`760 ms` over 5 hops) | Conversational SLA | Violates multi-hop budgets |
| **Tier 3 (`TraceOpsOtelEmitter`)** | Hot-path synchronous overhead | **`0 ms`** (async `BatchSpanProcessor` + `deque(maxlen=500)`) | `0 ms` overhead | Zero critical-path blocking |
| **Calibration Quality** | False-positive rate ($\alpha$) | **$\alpha \le 0.01$** (Youden's $J$ + CUSUM) | $\le 1\%$ false halts | Production-safe `ENFORCE` |
