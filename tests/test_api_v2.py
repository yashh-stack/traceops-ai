"""Tests for Phase 2 Control-Plane endpoints: summary, policy, simulation, SSE."""
from __future__ import annotations

import json

from fastapi.testclient import TestClient
from pydantic import SecretStr

from traceops.api import create_app
from traceops.config import TraceOpsSettings


def _dev_client() -> TestClient:
    settings = TraceOpsSettings(
        traceops_env="development",
        traceops_mode="enforce",
        max_identical_calls=3,
    )
    return TestClient(create_app(settings))


def _prod_client(token: str) -> TestClient:
    settings = TraceOpsSettings(
        traceops_env="production",
        traceops_mode="enforce",
        traceops_admin_token=SecretStr(token),
    )
    return TestClient(create_app(settings))


def test_cors_allows_traceops_ai_and_patch() -> None:
    client = _dev_client()
    resp = client.options(
        "/v1/policy",
        headers={
            "Origin": "https://traceops.ai",
            "Access-Control-Request-Method": "PATCH",
            "Access-Control-Request-Headers": "Content-Type,X-TraceOps-Admin-Key",
        },
    )
    assert resp.status_code == 200
    assert resp.headers.get("access-control-allow-origin") == "https://traceops.ai"
    assert "PATCH" in resp.headers.get("access-control-allow-methods", "")


def test_summary_and_simulate_attack_shadow_vs_enforce() -> None:
    client = _dev_client()

    # 1. Switch to shadow mode and simulate runaway_loop
    patch_resp = client.patch("/v1/policy", json={"mode": "shadow"})
    assert patch_resp.status_code == 200
    assert patch_resp.json()["policy"]["mode"] == "shadow"

    sim_shadow = client.post("/v1/simulate-attack", json={"scenario": "runaway_loop"})
    assert sim_shadow.status_code == 200
    data_shadow = sim_shadow.json()
    assert data_shadow["trace_id"].startswith("sim-")
    assert data_shadow["halted"] is False
    assert data_shadow["latest"]["decision"] == "HALT"
    assert data_shadow["latest"]["mode"] == "shadow"

    summary_shadow = client.get("/v1/summary").json()
    assert summary_shadow["mode"] == "shadow"
    assert summary_shadow["totals"]["shadow_caught"] >= 1
    assert summary_shadow["totals"]["total_simulated_usd_saved"] > 0

    # 2. Switch to enforce mode and simulate runaway_loop
    patch_enforce = client.patch("/v1/policy", json={"mode": "enforce"})
    assert patch_enforce.status_code == 200
    sim_enforce = client.post("/v1/simulate-attack", json={"scenario": "runaway_loop"})
    assert sim_enforce.status_code == 200
    data_enforce = sim_enforce.json()
    assert data_enforce["halted"] is True
    assert data_enforce["latest"]["action_taken"] == "HALTED"


def test_policy_patch_fail_closed_and_threshold_validation() -> None:
    # Production without token -> 503
    unconfigured = TestClient(create_app(TraceOpsSettings(traceops_env="production")))
    r503 = unconfigured.patch("/v1/policy", json={"mode": "shadow"})
    assert r503.status_code == 503

    # Production with token -> 401 on bad key, 422 on warn >= drift, 200 on valid
    prod = _prod_client("valid-token-123")
    r401 = prod.patch(
        "/v1/policy",
        json={"mode": "shadow"},
        headers={"X-TraceOps-Admin-Key": "wrong"},
    )
    assert r401.status_code == 401

    r422 = prod.patch(
        "/v1/policy",
        json={"warn_threshold": 0.70, "drift_threshold": 0.50},
        headers={"X-TraceOps-Admin-Key": "valid-token-123"},
    )
    assert r422.status_code == 422

    r200 = prod.patch(
        "/v1/policy",
        json={"mode": "shadow", "drift_threshold": 0.62, "warn_threshold": 0.42, "max_cost_usd": 1.25},
        headers={"X-TraceOps-Admin-Key": "valid-token-123"},
    )
    assert r200.status_code == 200
    policy = r200.json()["policy"]
    assert policy["mode"] == "shadow"
    assert policy["drift_threshold"] == 0.62
    assert policy["warn_threshold"] == 0.42
    assert policy["max_cost_usd"] == 1.25


def test_sse_events_stream_emits_scrubbed_snapshot() -> None:
    client = _dev_client()
    synthetic_key = "sk-" + "secret1234567890abcdef"
    # Emit a step containing a synthetic secret & email in arguments
    eval_resp = client.post(
        "/v1/evaluate-step",
        json={
            "tool_name": "query_gke_telemetry",
            "arguments": {"api_key": synthetic_key, "email": "alice@example.com"},
            "step_cost_usd": 0.02,
            "step_tokens": 120,
            "step_context": "query gke cluster telemetry",
            "scenario": "incident_triage",
            "trace_id": "sse-test-trace-1",
        },
    )
    assert eval_resp.status_code == 200

    # Read initial snapshot from SSE stream
    with client.stream("GET", "/v1/events/stream?max_events=1") as stream_resp:
        assert stream_resp.status_code == 200
        assert "text/event-stream" in stream_resp.headers["content-type"]
        lines: list[str] = []
        for line in stream_resp.iter_lines():
            if line:
                lines.append(line)
            if line.startswith("data: "):
                break

    data_lines = [ln for ln in lines if ln.startswith("data: ")]
    assert data_lines, f"Expected SSE data line, got: {lines}"
    payload = json.loads(data_lines[0].removeprefix("data: "))
    assert payload["trace_id"] == "sse-test-trace-1"
    raw_dump = json.dumps(payload)
    assert synthetic_key not in raw_dump
    assert "alice@example.com" not in raw_dump
