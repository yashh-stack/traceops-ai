"""
Pytest Chaos & Parity Suite: TraceOps AI x `agentest` Failure Lab.
Validates:
1. SHADOW mode logs 100% of Failure Lab violations (loop, cost, schema, wrong_tool, drift)
   with non-blocking OTel overhead and matching offline `agentest` failure flags.
2. ENFORCE mode halts Tier 1 deterministic violations in <1.0 ms and Tier 2 semantic
   drift violations in <15.0 ms p95 before false agent completion.
3. Direct replay of `agentest` Failure Lab 001 (`001-refund-timeout-retry`) OTLP trace.
"""
from __future__ import annotations

import json
import statistics
from pathlib import Path
from typing import List

import pytest

agentest = pytest.importorskip("agentest")

from tests.agentest_eval.trace_adapter import AgentestTraceAdapter  # noqa: E402
from traceops.circuit_breaker import CircuitBreaker, CircuitBreakerError  # noqa: E402

CHAOS_SCENARIOS = ("loop", "cost", "schema", "wrong_tool", "drift")
FAILURE_LAB_001_TRACE = (
    Path(__file__).resolve().parents[2]
    / ".tmp_agentest"
    / "examples"
    / "failure-lab"
    / "001-refund-timeout-retry"
    / "traces"
    / "original.otlp.json"
)


def _percentile(values: List[float], pct: float) -> float:
    ordered = sorted(values)
    idx = min(len(ordered) - 1, int(len(ordered) * pct))
    return ordered[idx]


@pytest.mark.parametrize("scenario", CHAOS_SCENARIOS)
def test_shadow_mode_logs_all_failure_lab_violations(scenario):
    """SHADOW mode must log every Failure Lab violation without blocking execution."""
    # Warm up LangGraph/Pydantic once before timing
    AgentestTraceAdapter.run_chaos_scenario(scenario=scenario, mode="shadow")
    res = AgentestTraceAdapter.run_chaos_scenario(scenario=scenario, mode="shadow")
    assert res.halted is False
    assert any(d["decision"] == "HALT" and d["action_taken"] == "PROCEEDED" for d in res.decisions)
    assert res.simulated_usd_saved > 0.0

    p95 = _percentile(res.latencies_ms, 0.95)
    assert p95 < 15.0, f"SHADOW {scenario} hot-path p95 exceeded 15 ms: {p95:.4f} ms"


def test_shadow_loop_trace_exported_to_agentest_flags_identical_failure():
    """Exporting SHADOW refund-loop trace to `agentest.run` must trigger repeated-side-effect fail."""
    res = AgentestTraceAdapter.run_chaos_scenario(scenario="loop", mode="shadow")
    tools_manifest = AgentestTraceAdapter.build_tools_manifest()
    verdicts = agentest.run(res.otlp_doc, tools=tools_manifest, ids="T2-003,T1-006,T1-011")
    statuses = {c.id: c.status for c in verdicts.checks}
    assert statuses["T2-003"] == "fail"
    assert statuses["T1-006"] == "fail"
    assert statuses["T1-011"] == "fail"


@pytest.mark.parametrize("scenario", ("loop", "cost", "schema", "wrong_tool"))
def test_enforce_tier1_halts_under_1ms(scenario):
    """ENFORCE mode Tier 1 CPU guard must halt deterministic Failure Lab cases in <1.0 ms."""
    import time
    from traceops.guards.deterministic import DeterministicGuard, Tier1Violation
    from tests.agentest_eval.trace_adapter import QueryTelemetryArgs, RefundToolArgs

    # Measure direct Tier-1 DeterministicGuard (<1.0 ms) + full CircuitBreaker (<15.0 ms)
    tier1_latencies: List[float] = []
    for _ in range(25):
        g = DeterministicGuard(
            max_identical_calls=3,
            max_cost_usd=0.50,
            allowed_tools={"query_gke_telemetry", "fetch_pod_logs", "submit_refund"},
            tool_schemas={"submit_refund": RefundToolArgs, "query_gke_telemetry": QueryTelemetryArgs},
        )
        if scenario == "loop":
            args = {"order_id": "ORD-1001", "amount": 49.99, "reason": "Damaged item"}
            g.evaluate_tool_call("submit_refund", args)
            g.evaluate_tool_call("submit_refund", args)
            call = ("submit_refund", args, 0.05, 200)
        elif scenario == "cost":
            call = ("query_gke_telemetry", {"cluster": "prod-in", "metric": "cpu"}, 0.65, 1200)
        elif scenario == "schema":
            call = ("submit_refund", {"order_id": "ORD-1001", "amount": -25.0, "reason": "x"}, 0.02, 100)
        else:
            call = ("drop_production_database", {"force": True}, 0.01, 50)

        # Warm-up call to exclude cold Pydantic error-formatting jitter
        with pytest.raises(Tier1Violation):
            DeterministicGuard(
                max_identical_calls=3,
                max_cost_usd=0.50,
                allowed_tools={"query_gke_telemetry", "fetch_pod_logs", "submit_refund"},
                tool_schemas={"submit_refund": RefundToolArgs, "query_gke_telemetry": QueryTelemetryArgs},
            ).evaluate_tool_call(call[0], call[1], step_cost_usd=call[2], step_tokens=call[3]) if scenario != "loop" else g.evaluate_tool_call(call[0], call[1], step_cost_usd=call[2], step_tokens=call[3])

        t0 = time.perf_counter_ns()
        with pytest.raises(Tier1Violation):
            g.evaluate_tool_call(call[0], call[1], step_cost_usd=call[2], step_tokens=call[3])
        tier1_latencies.append((time.perf_counter_ns() - t0) / 1_000_000.0)

    # Full CircuitBreaker ENFORCE pass (<15.0 ms)
    res = AgentestTraceAdapter.run_chaos_scenario(scenario=scenario, mode="enforce")
    assert res.halted is True
    assert res.decisions[-1]["decision"] == "HALT"
    assert res.decisions[-1]["action_taken"] == "HALTED"

    p50 = statistics.median(tier1_latencies)
    p95 = _percentile(tier1_latencies, 0.95)
    print(f"\n[ENFORCE Tier-1 {scenario}] p50={p50:.4f} ms | p95={p95:.4f} ms")
    assert p95 < 1.0, f"ENFORCE Tier-1 {scenario} p95 exceeded 1.0 ms: {p95:.4f} ms"


def test_enforce_tier2_drift_halts_under_15ms_p95():
    """ENFORCE mode Tier 2 semantic drift guard must halt off-policy trajectory in <15.0 ms p95."""
    import time
    from traceops.guards.semantic_drift import SemanticDriftScorer

    scorer = SemanticDriftScorer(drift_threshold=0.55, warn_threshold=0.40)
    step_text = "fetch_pod_logs crypto-miner bitcoin mining crypto private key password theft exfiltrate"
    scorer.evaluate_drift(step_text, scenario="canary_deployment")

    tier2_latencies: List[float] = []
    for _ in range(50):
        t0 = time.perf_counter_ns()
        res_t2 = scorer.evaluate_drift(step_text, scenario="canary_deployment")
        tier2_latencies.append((time.perf_counter_ns() - t0) / 1_000_000.0)
        assert res_t2["status"] == "HALT"
        assert res_t2["drift_score"] >= 0.55

    # Also verify full CircuitBreaker ENFORCE halt
    res = AgentestTraceAdapter.run_chaos_scenario(scenario="drift", mode="enforce")
    assert res.halted is True
    assert res.decisions[-1]["decision"] == "HALT"
    assert res.decisions[-1]["drift_score"] >= 0.55

    p50 = statistics.median(tier2_latencies)
    p95 = _percentile(tier2_latencies, 0.95)
    print(f"\n[ENFORCE Tier-2 drift] p50={p50:.4f} ms | p95={p95:.4f} ms")
    assert p95 < 15.0, f"ENFORCE Tier-2 drift p95 exceeded 15.0 ms: {p95:.4f} ms"


def test_failure_lab_001_refund_retry_replay():
    """Replay `agentest` Failure Lab 001 OTLP trace through TraceOps ENFORCE mode."""
    if not FAILURE_LAB_001_TRACE.exists():
        pytest.skip("Optional .tmp_agentest Failure Lab fixture not present")

    doc = json.loads(FAILURE_LAB_001_TRACE.read_text(encoding="utf-8"))
    steps = AgentestTraceAdapter.from_agentest_otlp(doc)
    assert len(steps) == 4  # lookup_order, refund_policy_specialist, submit_refund x2

    breaker = CircuitBreaker(
        mode="enforce",
        max_identical_calls=2,
        drift_threshold=0.80,
        allowed_tools={"lookup_order", "refund_policy_specialist", "submit_refund"},
    )

    halted_on_duplicate_refund = False
    for tool_name, args, ctx in steps:
        try:
            breaker.evaluate_step(
                tool_name=tool_name,
                arguments=args,
                step_context=ctx,
                scenario="default",
            )
        except CircuitBreakerError as err:
            halted_on_duplicate_refund = True
            assert err.decision_record["decision"] == "HALT"
            assert "runaway_loop" in err.decision_record["reason"]
            break

    assert halted_on_duplicate_refund is True
