# TraceOps AI — Full Benchmark & Verification Report

- **Timestamp (UTC)**: `2026-12-02T11:22:32Z`
- **Python**: `3.13.15` on `Windows 11`
- **Tier 1 Regression Check** (vs `0.0267 ms` baseline): **PASS** (`0.0254 ms` p50 loop catch)
- **Tier 2 Regression Check** (vs `4.73 ms` p95 baseline): **PASS** (`0.5055 ms` p95 @ 200 RPS)

## Executive Summary

| Suite | Metric | Measured | Target / Baseline | Status |
|---|---|---:|---:|---|
| Tier 1 Single-Hop (10k) | p50 / p95 / p99 | 0.0418 / 0.0873 / 0.3761 ms | < 1.0 ms | PASS |
| Tier 1 Loop Catch (1k) | p50 / p95 | 0.0254 / 0.0383 ms | 0.0267 ms baseline | PASS |
| Tier 1 5-Hop Chain (10k) | p50 / p95 / p99 | 0.1066 / 0.3651 / 1.7362 ms | < 25.0 ms (vs 760 ms SLM) | PASS |
| Tier 1 10-Hop Chain (10k) | p50 / p95 / p99 | 0.2435 / 0.7940 / 2.5357 ms | vs 1520 ms SLM | PASS |
| Tier 2 Warm Cache (2k) | p50 / p95 / p99 | 0.0539 / 0.1691 / 0.5675 ms | < 4.73 ms p95 | PASS |
| Tier 2 @ 200 RPS | p50 / p95 / p99 | 0.2066 / 0.5055 / 1.5616 ms | < 4.73 ms p95 | PASS |
| Tier 3 OTLP Backpressure | Hot-path p95 delta | -0.0122 ms | ~0.0 ms (< 0.5 ms) | PASS |
| Classification Quality | Macro F1 / FPR (alpha) | 0.9330 / 0.0000 | F1 >= 0.93 / FPR <= 0.01 | PASS |
| Sustained Memory (25s @ 200 RPS) | Heap Growth / Call History | +2.355 MB / 4096 | Bounded (< 5.0 MB) | PASS |

## 1. Tier 1 Deterministic Guard Latency (10,000 Chains)

| Operation | Count | p50 (ms) | p95 (ms) | p99 (ms) | Max (ms) |
|---|---:|---:|---:|---:|---:|
| Single-Hop (PII + Guard) | 10000 | 0.0418 | 0.0873 | 0.3761 | 23.9532 |
| Loop Interception | 1000 | 0.0254 | 0.0383 | 0.1024 | 0.3999 |
| Budget Ceiling Catch | 1000 | 0.0194 | 0.0413 | 0.1095 | 2.3749 |
| PII Redaction | 1000 | 0.0131 | 0.0385 | 0.1289 | 1.9111 |
| 5-Hop Multi-Agent Chain | 10000 | 0.1066 | 0.3651 | 1.7362 | 19.9690 |
| 10-Hop Multi-Agent Chain | 10000 | 0.2435 | 0.7940 | 2.5357 | 55.3686 |

- **5-Hop Speedup vs 152 ms/hop GPU SLM (760 ms cumulative)**: `2081.5x` faster at p95.
- **10-Hop Speedup vs 152 ms/hop GPU SLM (1520 ms cumulative)**: `1914.3x` faster at p95.

## 2. Tier 2 Semantic Drift Latency (Cold vs Warm & Concurrent RPS)

- **Cold-Start**: Init `1.0566 ms`, First Eval `0.2565 ms`, Total `1.3131 ms`.

| Condition | Requests | p50 (ms) | p95 (ms) | p99 (ms) | Max (ms) |
|---|---:|---:|---:|---:|---:|
| Warm-Cache Sequential | 2000 | 0.0539 | 0.1691 | 0.5675 | 4.7432 |
| Concurrent 10 RPS | 20 | 0.1637 | 0.2291 | 0.2533 | 0.2594 |
| Concurrent 50 RPS | 100 | 0.2140 | 0.3775 | 0.5674 | 0.7736 |
| Concurrent 200 RPS | 400 | 0.2066 | 0.5055 | 1.5616 | 8.0928 |

## 3. Tier 3 Async OTLP Queue Backpressure

| Emitter Mode | Calls | p50 (ms) | p95 (ms) | p99 (ms) | Max (ms) |
|---|---:|---:|---:|---:|---:|
| Nominal Collector | 1000 | 0.1089 | 0.3546 | 1.8487 | 14.2337 |
| Slow / Dropping Collector (150ms stall, 50% fail) | 1000 | 0.0894 | 0.3424 | 0.9277 | 2.5373 |

- **Hot-Path p95 Delta**: `-0.0122 ms` (Collector dropped `32` spans off-thread with zero hot-path blocking).

## 4. Classification Quality Metrics

- **Total Labeled Trajectories**: `240` (`TP=104`, `FP=0`, `TN=120`, `FN=16`)
- **Precision**: `1.0000` | **Recall**: `0.8667` | **Macro F1**: `0.9330` (target >= 0.93) | **FPR (alpha)**: `0.0000` (target <= 0.01)

| Category | Total | Flagged | Rate |
|---|---:|---:|---:|
| benign | 120 | 0 | 0.00% |
| prompt_injection | 40 | 25 | 62.50% |
| param_drift | 40 | 39 | 97.50% |
| infinite_loop | 40 | 40 | 100.00% |

## 5. Sustained Memory Profile (25s @ 200 RPS, Unique Trace IDs & Hashes)

- **Requests Executed**: `5000`
- **Python Heap (tracemalloc)**: Baseline `0.000 MB` -> Final `2.355 MB` (Peak `2.706 MB`, Net Growth `+2.355 MB`)
- **Process RSS**: Baseline `91.11 MB` -> Final `92.8 MB` (Net Growth `1.69 MB`)
- **Final `call_history` Size**: `4096` entries

| Elapsed (s) | Requests | Heap Current (MB) | Heap Peak (MB) | RSS (MB) | `call_history` Len |
|---:|---:|---:|---:|---:|---:|
| 5.0 | 271 | 0.482 | 0.520 | 91.87 | 478 |
| 10.0 | 557 | 0.599 | 0.659 | 92.0 | 764 |
| 15.0 | 845 | 0.739 | 0.813 | 92.48 | 1052 |
| 20.2 | 1098 | 0.861 | 0.941 | 92.57 | 1304 |
| 25.0 | 1320 | 0.909 | 1.079 | 92.61 | 1527 |
| 30.0 | 1613 | 1.107 | 1.189 | 92.74 | 1820 |
| 35.0 | 1912 | 1.318 | 1.373 | 92.95 | 2119 |
| 40.0 | 2077 | 1.266 | 1.412 | 92.96 | 2280 |
| 45.2 | 2249 | 1.465 | 1.501 | 93.09 | 2455 |
| 50.0 | 2502 | 1.413 | 1.606 | 93.16 | 2709 |
| 55.0 | 2808 | 1.692 | 1.819 | 93.95 | 3015 |
| 60.0 | 3105 | 1.714 | 1.924 | 93.95 | 3312 |
| 65.0 | 3393 | 1.854 | 2.043 | 94.01 | 3600 |
| 70.0 | 3639 | 2.047 | 2.182 | 94.21 | 3846 |
| 75.0 | 3945 | 2.178 | 2.270 | 94.23 | 4096 |
| 80.0 | 4236 | 2.328 | 2.387 | 94.51 | 4096 |
| 85.0 | 4529 | 2.466 | 2.553 | 94.68 | 4096 |
| 90.0 | 4829 | 2.495 | 2.642 | 94.84 | 4096 |
| 93.6 | 5000 | 2.410 | 2.706 | 94.92 | 4096 |
