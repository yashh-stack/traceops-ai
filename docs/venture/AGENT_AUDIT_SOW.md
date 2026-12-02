# Statement of Work (SOW): 14-Day Agent Reliability Audit

**Provider:** TraceOps AI | **Client:** `[Client Company Name]`  
**Engagement Fee:** **`$1,500 USD`** (100% creditable toward Stage 3 Pro/Team SaaS within 14 days of completion)  
**Duration:** 14 Calendar Days | **Execution Mode:** `SHADOW` (Days 1–13) -> `ENFORCE` (Day 14)

---

## 1. Objective & Zero-Risk Guarantee

Identify, quantify, and eliminate runaway tool-call loops, token/USD budget overruns, and semantic prompt drift in `[Client Company Name]`'s production AI agents—without adding GPU infrastructure or degrading user-facing latency (**`<15.0 ms` p95 CPU hot-path SLO**; **`0 ms`** async OTLP telemetry overhead).

---

## 2. 14-Day Delivery Milestones

| Milestone | Timeline | Deliverables & Activities | Exit Criteria |
| :--- | :--- | :--- | :--- |
| **Phase 1: `SHADOW` SDK Install** | **Days 1–2** | - Integrate `traceops` `@guard(mode="shadow")` decorator or FastAPI proxy (`POST /v1/evaluate-step`) on up to 3 target agent workflows.<br>- Configure Tier 1 deterministic ceilings (max identical calls, USD/token caps, tool allowlist) and pre-export PII redaction. | Telemetry flowing to OTel sink with `0%` traffic blocking and `<15 ms` hot-path p95 verified. |
| **Phase 2: Drift & Loop Telemetry Report** | **Day 7** | - Deliver **Mid-Point Telemetry Audit Report** covering 7 days of live `SHADOW` traces.<br>- Quantify exact duplicate-loop hashes caught, tool-parameter/semantic drift distributions, and **Simulated USD Saved**.<br>- Calibrate Tier 2 thresholds using Youden's $J$ & CUSUM ($\alpha \le 0.01$ false-positive ceiling). | Client sign-off on calibrated `warn_threshold` and `drift_threshold` for target workflows. |
| **Phase 3: `ENFORCE` Rollout & ROI Readout** | **Days 12–14** | - Flip approved workflows from `SHADOW` to `ENFORCE` (`CircuitBreakerError` / `HTTP 403 CIRCUIT_BREAKER_HALT`).<br>- Deliver **Executive ROI & Architecture Readout**: prevented spend, latency vs. `152 ms` GPU SLM baseline, and downstream OTel/LangSmith ingestion savings. | Production `ENFORCE` active with `<1%` false-positive rate and signed ROI summary. |

---

## 3. Ground-Truth Performance & Security Guarantees

- **Hot-Path Latency:** Tier 1 deterministic checks in `0.0244–0.0267 ms`; Tier 2 CPU drift scoring in `1.44 ms` (Linux CI p95) / `4.73 ms` p95 under load (vs. `152 ms` GPU SLM baseline).
- **Cold-Path Isolation:** `0 ms` synchronous overhead for OTel span export and async evaluation.
- **Data Privacy:** All attributes and payloads are scrubbed via `redact_payload` / `redact_string` before leaving the application container.

---

## 4. Client Prerequisites & Commercial Terms

1. **Client Access:** Staging/production repo access (or container deployment slot) for up to 3 agent workflows and 1 technical point of contact (30-min kickoff + 30-min Day 14 readout).
2. **Payment:** `$1,500 USD` due upon SOW signature (`Net 7`).
3. **SaaS Credit:** If Client subscribes to TraceOps Pro/Team SaaS (`$500–$2,000/mo`) within 14 days of Day 14 readout, the full `$1,500` audit fee is credited to the subscription.

| **TraceOps AI** | **`[Client Company Name]`** |
| :--- | :--- |
| Name: Yash Sharma | Name: `[Authorized Signatory]` |
| Title: Founder, TraceOps AI | Title: `[Title]` |
| Date: `____ / ____ / 2026` | Date: `____ / ____ / 2026` |
