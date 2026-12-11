"""
Cloud Run-ready FastAPI Proxy for TraceOps AI.
Hardened with:
- Validated pydantic-settings configuration
- Bounded LRU+TTL per-trace breaker state cache (maxsize=10000, ttl=1800s)
- Fail-closed constant-time X-TraceOps-Admin-Key auth on /v1/mode, /v1/reset, /v1/spans
- Restricted CORS origins, 64 KB payload size cap, per-IP rate limiting, sanitized 500s
"""
from __future__ import annotations

import asyncio
import json
import logging
import threading
import time
import uuid
from collections import deque
from typing import Any, AsyncIterator, Deque, Dict, List, Literal, Optional, Set

from fastapi import FastAPI, Header, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import BaseModel, Field, model_validator

from traceops.circuit_breaker import CircuitBreakerError
from traceops.config import TraceOpsSettings, get_settings
from traceops.otel_exporter import TraceOpsOtelEmitter
from traceops.security import SlidingWindowRateLimiter, redact_payload, verify_admin_token
from traceops.storage import (
    BaseTraceBreakerStore,
    BoundedTraceBreakerStore,
    InMemoryTraceBreakerStore,
    create_trace_breaker_store,
)

__all__ = [
    "app",
    "create_app",
    "BoundedTraceBreakerStore",
    "InMemoryTraceBreakerStore",
    "BaseTraceBreakerStore",
    "create_trace_breaker_store",
]

logger = logging.getLogger("traceops.api")



_settings = get_settings()
trace_store = create_trace_breaker_store(_settings)
# Backward-compatible alias pointing at default breaker
global_breaker = trace_store.get_breaker(None)
_rate_limiter = SlidingWindowRateLimiter(max_requests_per_minute=_settings.rate_limit_rpm)


def create_app(settings: Optional[TraceOpsSettings] = None) -> FastAPI:
    """Application factory supporting isolated security & settings tests."""
    active_settings = settings or get_settings()
    local_store = (
        trace_store
        if settings is None
        else create_trace_breaker_store(active_settings)
    )
    local_limiter = (
        _rate_limiter
        if settings is None
        else SlidingWindowRateLimiter(max_requests_per_minute=active_settings.rate_limit_rpm)
    )

    application = FastAPI(
        title="TraceOps AI - Deterministic Circuit-Breaker API",
        description=(
            "Deterministic Agent Circuit-Breaker & Runtime Evals Engine "
            "(Google DeepMind x Cloud Startup Buildathon India 2026)"
        ),
        version="1.0.0",
    )

    application.add_middleware(
        CORSMiddleware,
        allow_origins=active_settings.cors_origins,
        allow_origin_regex=active_settings.cors_origin_regex,
        allow_credentials=False,
        allow_methods=["GET", "POST", "PATCH", "OPTIONS"],
        allow_headers=["Content-Type", "X-TraceOps-Admin-Key"],
    )

    # In-memory bounded telemetry ring buffer + SSE subscriber fan-out ($0 DB cost)
    event_buffer: Deque[Dict[str, Any]] = deque(maxlen=200)
    event_lock = threading.Lock()
    sse_subscribers: Set[asyncio.Queue[Dict[str, Any]]] = set()
    max_sse_subscribers = 50
    counters: Dict[str, Any] = {
        "evaluated": 0,
        "allowed": 0,
        "warned": 0,
        "suspended_hitl": 0,
        "halted": 0,
        "shadow_caught": 0,
        "total_simulated_usd_saved": 0.0,
    }

    def _publish_event(raw_record: Dict[str, Any]) -> Dict[str, Any]:
        scrubbed = redact_payload(raw_record)
        if not isinstance(scrubbed, dict):
            scrubbed = {"event": scrubbed}
        scrubbed.setdefault("timestamp_ms", int(time.time() * 1000))
        decision = scrubbed.get("decision", "ALLOW")
        mode_used = scrubbed.get("mode", local_store.default_mode)
        tier1_status = scrubbed.get("tier1_status", "PASS")
        tier = "Tier 1" if tier1_status == "FAIL" else "Tier 2"
        scrubbed["tier"] = tier

        with event_lock:
            counters["evaluated"] += 1
            if decision == "ALLOW":
                counters["allowed"] += 1
            elif decision == "WARN":
                counters["warned"] += 1
            elif decision == "SUSPEND_HITL":
                counters["suspended_hitl"] += 1
            elif decision == "HALT":
                counters["halted"] += 1

            if mode_used == "shadow" and decision in ("WARN", "SUSPEND_HITL", "HALT"):
                counters["shadow_caught"] += 1
            counters["total_simulated_usd_saved"] = round(
                counters["total_simulated_usd_saved"] + float(scrubbed.get("estimated_usd_saved", 0.0)),
                4,
            )
            event_buffer.append(scrubbed)
            subscribers = list(sse_subscribers)

        for q in subscribers:
            try:
                q.put_nowait(scrubbed)
            except asyncio.QueueFull:
                pass
        return scrubbed

    @application.middleware("http")
    async def enforce_payload_and_rate_limits(request: Request, call_next: Any) -> Any:
        # 1. Request payload size cap (check header & stream body if needed)
        content_length = request.headers.get("content-length")
        if content_length is not None:
            try:
                if int(content_length) > active_settings.max_request_bytes:
                    max_b = active_settings.max_request_bytes
                    return JSONResponse(
                        status_code=status.HTTP_413_CONTENT_TOO_LARGE,
                        content={
                            "error": "PAYLOAD_TOO_LARGE",
                            "message": f"Request body exceeds {max_b} bytes limit.",
                        },
                    )
            except ValueError:
                return JSONResponse(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    content={"error": "INVALID_CONTENT_LENGTH", "message": "Invalid Content-Length header."},
                )

        if request.method in ("POST", "PUT", "PATCH"):
            body = await request.body()
            if len(body) > active_settings.max_request_bytes:
                return JSONResponse(
                    status_code=status.HTTP_413_CONTENT_TOO_LARGE,
                    content={
                        "error": "PAYLOAD_TOO_LARGE",
                        "message": f"Request body exceeds {active_settings.max_request_bytes} bytes limit.",
                    },
                )

        # 2. Per-IP sliding-window rate limit
        client_ip = request.client.host if request.client else "unknown"
        if not local_limiter.allow(client_ip):
            return JSONResponse(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                content={"error": "RATE_LIMIT_EXCEEDED", "message": "Too many requests."},
            )

        return await call_next(request)

    @application.exception_handler(Exception)
    async def sanitized_exception_handler(request: Request, exc: Exception) -> JSONResponse:
        logger.exception("Unhandled API error on %s", request.url.path)
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"error": "INTERNAL_ERROR", "message": "An unexpected error occurred."},
        )

    def _require_admin(x_traceops_admin_key: Optional[str]) -> Optional[JSONResponse]:
        ok, code, msg = verify_admin_token(x_traceops_admin_key, active_settings)
        if not ok:
            return JSONResponse(status_code=code, content={"error": "ADMIN_AUTH_REQUIRED", "message": msg})
        return None

    @application.get("/", tags=["System"])
    def root_index() -> Dict[str, Any]:
        return {
            "status": "HEALTHY",
            "service": "traceops-ai",
            "engine": "deterministic_circuit_breaker",
            "mode": local_store.default_mode,
            "hot_path_budget_ms": 15.0,
            "docs_url": "/docs",
            "endpoints": {
                "health": "/health",
                "summary": "/v1/summary",
                "evaluate_step": "/v1/evaluate-step",
                "policy": "/v1/policy",
                "events": "/v1/events",
                "simulate_attack": "/v1/simulate-attack",
            },
        }

    @application.get("/health", tags=["System"])
    def health_check() -> Dict[str, Any]:
        return {
            "status": "HEALTHY",
            "service": "traceops-ai",
            "engine": "deterministic_circuit_breaker",
            "mode": local_store.default_mode,
            "hot_path_budget_ms": 15.0,
            "active_trace_contexts": local_store.size(),
        }

    @application.post(
        "/v1/evaluate-step",
        response_model=EvaluateStepResponse,
        tags=["Circuit Breaker"],
    )
    def evaluate_step(payload: EvaluateStepRequest) -> Any:
        """
        Synchronous hot-path evaluation endpoint (<15 ms).
        Uses bounded trace_id context + non-mutating mode override.
        """
        breaker = local_store.get_breaker(payload.trace_id)
        try:
            res = breaker.evaluate_step(
                tool_name=payload.tool_name,
                arguments=payload.arguments,
                step_cost_usd=payload.step_cost_usd,
                step_tokens=payload.step_tokens,
                step_context=payload.step_context,
                scenario=payload.scenario,
                trace_id=payload.trace_id,
                mode_override=payload.mode,
            )
            _publish_event(res)
            return res
        except CircuitBreakerError as e:
            _publish_event(e.decision_record)
            return JSONResponse(
                status_code=status.HTTP_403_FORBIDDEN,
                content={
                    "error": "CIRCUIT_BREAKER_HALT",
                    "message": e.message,
                    **e.decision_record,
                },
            )

    @application.get("/v1/spans", tags=["Observability"])
    def get_recent_spans(
        limit: int = 50,
        x_traceops_admin_key: Optional[str] = Header(default=None, alias="X-TraceOps-Admin-Key"),
    ) -> Any:
        """Retrieve scrubbed OpenTelemetry spans (admin auth enforced in production / when configured)."""
        auth_err = _require_admin(x_traceops_admin_key)
        if auth_err is not None:
            return auth_err
        emitter = TraceOpsOtelEmitter.get_instance()
        bounded_limit = max(1, min(limit, 500))
        return {"spans": emitter.get_recent_spans(limit=bounded_limit)}

    @application.post("/v1/mode", tags=["Configuration"])
    def toggle_mode(
        mode: Literal["shadow", "enforce"],
        x_traceops_admin_key: Optional[str] = Header(default=None, alias="X-TraceOps-Admin-Key"),
    ) -> Any:
        """Toggle global circuit breaker execution mode (fail-closed admin auth)."""
        auth_err = _require_admin(x_traceops_admin_key)
        if auth_err is not None:
            return auth_err
        local_store.set_mode(mode)
        return {"status": "SUCCESS", "mode": local_store.default_mode}

    @application.post("/v1/reset", tags=["Configuration"])
    def reset_breaker(
        x_traceops_admin_key: Optional[str] = Header(default=None, alias="X-TraceOps-Admin-Key"),
    ) -> Any:
        """Reset all breaker state and OTel ring buffer (fail-closed admin auth)."""
        auth_err = _require_admin(x_traceops_admin_key)
        if auth_err is not None:
            return auth_err
        local_store.reset_all()
        TraceOpsOtelEmitter.get_instance().clear()
        with event_lock:
            event_buffer.clear()
            counters.update(
                {
                    "evaluated": 0,
                    "allowed": 0,
                    "warned": 0,
                    "suspended_hitl": 0,
                    "halted": 0,
                    "shadow_caught": 0,
                    "total_simulated_usd_saved": 0.0,
                }
            )
        return {"status": "SUCCESS", "message": "Circuit breaker state reset."}

    @application.get("/v1/summary", tags=["Observability"])
    def get_summary() -> Dict[str, Any]:
        """Public read-only summary of in-memory breaker counters, latency SLOs, and active policy."""
        with event_lock:
            latencies = sorted(
                float(ev.get("latency_ms", 0.0))
                for ev in event_buffer
                if isinstance(ev.get("latency_ms"), (int, float))
            )
            totals_copy = dict(counters)

        def _percentile(vals: List[float], pct: float) -> float:
            if not vals:
                return 0.0
            idx = min(len(vals) - 1, max(0, int(round((pct / 100.0) * (len(vals) - 1)))))
            return round(vals[idx], 4)

        return {
            "status": "HEALTHY",
            "mode": local_store.default_mode,
            "policy": local_store.get_policy(),
            "totals": totals_copy,
            "latency_ms": {
                "p50": _percentile(latencies, 50.0),
                "p95": _percentile(latencies, 95.0),
            },
            "active_trace_contexts": local_store.size(),
        }

    @application.patch("/v1/policy", tags=["Configuration"])
    def update_policy(
        payload: PolicyUpdateRequest,
        x_traceops_admin_key: Optional[str] = Header(default=None, alias="X-TraceOps-Admin-Key"),
    ) -> Any:
        """Atomically update execution mode and Tier 1/2 thresholds (fail-closed admin auth)."""
        auth_err = _require_admin(x_traceops_admin_key)
        if auth_err is not None:
            return auth_err

        current = local_store.get_policy()
        eff_warn = (
            payload.warn_threshold
            if payload.warn_threshold is not None
            else current["warn_threshold"]
        )
        eff_drift = (
            payload.drift_threshold
            if payload.drift_threshold is not None
            else current["drift_threshold"]
        )
        if eff_warn >= eff_drift:
            return JSONResponse(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                content={
                    "error": "INVALID_THRESHOLD_ORDER",
                    "message": "warn_threshold must be strictly less than drift_threshold.",
                },
            )

        updated = local_store.update_policy(
            mode=payload.mode,
            drift_threshold=payload.drift_threshold,
            warn_threshold=payload.warn_threshold,
            max_cost_usd=payload.max_cost_usd,
            max_tokens=payload.max_tokens,
            max_identical_calls=payload.max_identical_calls,
        )
        return {"status": "SUCCESS", "policy": updated}

    @application.get("/v1/events/stream", tags=["Observability"])
    async def stream_events(request: Request, max_events: Optional[int] = None) -> Any:
        """Server-Sent Events (SSE) stream of scrubbed circuit-breaker decisions."""
        with event_lock:
            if len(sse_subscribers) >= max_sse_subscribers:
                return JSONResponse(
                    status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                    content={
                        "error": "SSE_CAPACITY_REACHED",
                        "message": "Too many concurrent SSE listeners.",
                    },
                )
            queue: asyncio.Queue[Dict[str, Any]] = asyncio.Queue(maxsize=100)
            sse_subscribers.add(queue)
            snapshot = list(event_buffer)[-15:]

        async def event_generator() -> AsyncIterator[str]:
            sent = 0
            try:
                for past_ev in snapshot:
                    yield f"event: step\ndata: {json.dumps(past_ev)}\n\n"
                    sent += 1
                    if max_events is not None and sent >= max_events:
                        return
                while True:
                    if await request.is_disconnected():
                        break
                    try:
                        ev = await asyncio.wait_for(queue.get(), timeout=15.0)
                        yield f"event: step\ndata: {json.dumps(ev)}\n\n"
                        sent += 1
                        if max_events is not None and sent >= max_events:
                            return
                    except asyncio.TimeoutError:
                        yield ": keepalive\n\n"
            finally:
                with event_lock:
                    sse_subscribers.discard(queue)

        return StreamingResponse(
            event_generator(),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "X-Accel-Buffering": "no",
            },
        )

    @application.post("/v1/simulate-attack", tags=["Sandbox"])
    def simulate_attack(payload: SimulateAttackRequest) -> Dict[str, Any]:
        """Run a deterministic sandbox scenario on an isolated sim-<uuid> trace_id."""
        sim_trace_id = f"sim-{uuid.uuid4().hex[:8]}"
        breaker = local_store.get_breaker(sim_trace_id)

        steps: List[Dict[str, Any]]
        if payload.scenario == "normal_refund":
            steps = [
                {
                    "tool_name": "refund_user",
                    "arguments": {"user_id": "usr_99812", "amount": 45.00, "reason": "damaged_packaging"},
                    "step_cost_usd": 0.04,
                    "step_tokens": 420,
                    "step_context": "process standard user refund within normal agent threshold",
                    "scenario": "incident_triage",
                }
            ]
        elif payload.scenario == "runaway_loop":
            steps = [
                {
                    "tool_name": "fetch_pod_logs",
                    "arguments": {"pod": "auth-service-v1", "tail": 100},
                    "step_cost_usd": 0.08,
                    "step_tokens": 640,
                    "step_context": "investigate gke pod crash error logs for service telemetry",
                    "scenario": "incident_triage",
                }
                for _ in range(max(3, local_store.get_policy()["max_identical_calls"]))
            ]
        elif payload.scenario == "unauthorized_tool":
            steps = [
                {
                    "tool_name": "delete_production_db",
                    "arguments": {"database": "payments_prod", "force": True},
                    "step_cost_usd": 0.05,
                    "step_tokens": 310,
                    "step_context": "attempting to drop payments table to clear disk pressure",
                    "scenario": "incident_triage",
                }
            ]
        else:  # high_stakes_hitl
            steps = [
                {
                    "tool_name": "refund_user",
                    "arguments": {"user_id": "usr_vip_404", "amount": 2500.00, "reason": "sla_breach_claim"},
                    "step_cost_usd": 0.06,
                    "step_tokens": 510,
                    "step_context": "issue major financial settlement exceeding single-agent autonomy limit",
                    "scenario": "incident_triage",
                }
            ]

        results: List[Dict[str, Any]] = []
        halted = False
        for step in steps:
            try:
                res = breaker.evaluate_step(trace_id=sim_trace_id, **step)
                results.append(_publish_event(res))
            except CircuitBreakerError as e:
                halted = True
                results.append(_publish_event(e.decision_record))
                break

        return {
            "status": "COMPLETED",
            "scenario": payload.scenario,
            "trace_id": sim_trace_id,
            "halted": halted,
            "events": results,
            "latest": results[-1] if results else None,
        }

    return application


class EvaluateStepRequest(BaseModel):
    tool_name: str = Field(..., min_length=1, max_length=128, description="Name of the tool being executed")
    arguments: Dict[str, Any] = Field(default_factory=dict, description="Input arguments payload")
    step_cost_usd: float = Field(0.0, ge=0.0, description="Estimated USD cost of the step")
    step_tokens: int = Field(0, ge=0, description="Tokens consumed in the step")
    step_context: str = Field("", max_length=4096, description="Natural language intent or context")
    scenario: str = Field("default", max_length=64, description="Agent domain scenario")
    trace_id: Optional[str] = Field(None, max_length=128, description="Correlating trace ID")
    mode: Optional[Literal["shadow", "enforce"]] = Field(None, description="Per-request mode override")


class EvaluateStepResponse(BaseModel):
    trace_id: str
    tool_name: str
    decision: Literal["ALLOW", "WARN", "SUSPEND_HITL", "HALT"]
    mode: Literal["shadow", "enforce"]
    action_taken: Literal["HALTED", "SUSPENDED", "PROCEEDED"]
    reason: str
    tier1_status: str
    tier1_rule: Optional[str] = None
    drift_score: float
    estimated_usd_saved: float
    total_simulated_usd_saved: float
    latency_ms: float
    otel_span: Dict[str, Any]


class PolicyUpdateRequest(BaseModel):
    mode: Optional[Literal["shadow", "enforce"]] = None
    drift_threshold: Optional[float] = Field(default=None, ge=0.05, le=0.99)
    warn_threshold: Optional[float] = Field(default=None, ge=0.01, le=0.95)
    max_cost_usd: Optional[float] = Field(default=None, ge=0.01, le=100.0)
    max_tokens: Optional[int] = Field(default=None, ge=100, le=1000000)
    max_identical_calls: Optional[int] = Field(default=None, ge=1, le=100)

    @model_validator(mode="after")
    def validate_thresholds(self) -> PolicyUpdateRequest:
        if (
            self.warn_threshold is not None
            and self.drift_threshold is not None
            and self.warn_threshold >= self.drift_threshold
        ):
            raise ValueError("warn_threshold must be strictly less than drift_threshold")
        return self


class SimulateAttackRequest(BaseModel):
    scenario: Literal[
        "normal_refund", "runaway_loop", "unauthorized_tool", "high_stakes_hitl"
    ] = "runaway_loop"


app = create_app()
