"""
Asynchronous OpenTelemetry Span Exporter for TraceOps AI.
Uses BatchSpanProcessor with bounded queue & short export timeout off the critical path,
5-10% nominal + 100% HALT/SUSPEND_HITL sampling, and a bounded deque(maxlen=500) ring buffer.
All payloads are scrubbed for PII/secrets before leaving the container.
"""
from __future__ import annotations

import logging
import threading
import zlib
from collections import deque
from typing import Any, Deque, Dict, List, Optional, Sequence

from opentelemetry.sdk.trace import ReadableSpan, TracerProvider
from opentelemetry.sdk.trace.export import (
    BatchSpanProcessor,
    SpanExporter,
    SpanExportResult,
)
from opentelemetry.trace import Status, StatusCode

from traceops.config import get_settings
from traceops.security import redact_payload, redact_string

logger = logging.getLogger("traceops.otel")


class BoundedRingBufferSpanExporter(SpanExporter):
    """Thread-safe OTel SpanExporter retaining at most `maxlen` spans in memory."""

    def __init__(self, maxlen: int = 500):
        self._buffer: Deque[ReadableSpan] = deque(maxlen=maxlen)
        self._lock = threading.Lock()
        self._shutdown = False

    def export(self, spans: Sequence[ReadableSpan]) -> SpanExportResult:
        if self._shutdown:
            return SpanExportResult.FAILURE
        with self._lock:
            for span in spans:
                self._buffer.append(span)
        return SpanExportResult.SUCCESS

    def shutdown(self) -> None:
        self._shutdown = True

    def force_flush(self, timeout_millis: int = 1000) -> bool:
        return True

    def get_finished_spans(self) -> List[ReadableSpan]:
        with self._lock:
            return list(self._buffer)

    def clear(self) -> None:
        with self._lock:
            self._buffer.clear()


class TraceOpsOtelEmitter:
    """
    Async-batched OpenTelemetry Span Emitter with tail-biased sampling
    (100% of HALT/SUSPEND_HITL traces, 5-10% of nominal traces) and bounded ring buffer.
    """

    _instance: Optional[TraceOpsOtelEmitter] = None

    def __init__(
        self,
        maxlen: Optional[int] = None,
        max_queue_size: Optional[int] = None,
        export_timeout_millis: Optional[int] = None,
        nominal_sample_rate: Optional[float] = None,
    ):
        settings = get_settings()
        self.maxlen = maxlen if maxlen is not None else settings.otel_ring_buffer_maxlen
        self.max_queue_size = (
            max_queue_size if max_queue_size is not None else settings.otel_queue_size
        )
        self.export_timeout_millis = (
            export_timeout_millis
            if export_timeout_millis is not None
            else settings.otel_export_timeout_ms
        )
        self.nominal_sample_rate = (
            nominal_sample_rate
            if nominal_sample_rate is not None
            else settings.otel_nominal_sample_rate
        )

        self.span_exporter = BoundedRingBufferSpanExporter(maxlen=self.maxlen)
        self.span_processor = BatchSpanProcessor(
            self.span_exporter,
            max_queue_size=self.max_queue_size,
            schedule_delay_millis=200,
            export_timeout_millis=self.export_timeout_millis,
            max_export_batch_size=min(256, self.max_queue_size),
        )
        self.tracer_provider = TracerProvider()
        self.tracer_provider.add_span_processor(self.span_processor)

        # Wire external OTLP / Cloud Trace exporter if configured
        if settings.enable_cloud_trace or settings.otel_exporter_otlp_endpoint:
            self._setup_cloud_trace_exporter(settings)

        self.tracer = self.tracer_provider.get_tracer("traceops.circuit_breaker", "0.2.0")

    def _setup_cloud_trace_exporter(self, settings: Any) -> None:
        """
        Configure secondary non-blocking BatchSpanProcessor targeting Cloud Trace or OTLP endpoint.
        Gracefully fails open if collector is unreachable.
        """
        try:
            from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
            endpoint = settings.otel_exporter_otlp_endpoint or "http://localhost:4318/v1/traces"
            otlp_exporter = OTLPSpanExporter(
                endpoint=endpoint,
                timeout=int(settings.otel_export_timeout_ms / 1000) or 1,
            )
            otlp_processor = BatchSpanProcessor(
                otlp_exporter,
                max_queue_size=self.max_queue_size,
                schedule_delay_millis=500,
                export_timeout_millis=self.export_timeout_millis,
                max_export_batch_size=min(128, self.max_queue_size),
            )
            self.tracer_provider.add_span_processor(otlp_processor)
            logger.info("External OTLP/Cloud Trace exporter wired to %s", endpoint)
        except Exception as exc:
            logger.warning(
                "Could not initialize external OTLP exporter (%s); using in-memory ring buffer.",
                exc,
            )

    @classmethod
    def get_instance(cls) -> TraceOpsOtelEmitter:
        if cls._instance is None:
            cls._instance = TraceOpsOtelEmitter()
        return cls._instance

    def _should_sample(self, trace_id_str: str, decision: str) -> bool:
        """Sample 100% of tripped breakers / HITL; sample nominal traces at configured rate."""
        if decision in ("HALT", "SUSPEND_HITL"):
            return True
        if self.nominal_sample_rate >= 1.0:
            return True
        if self.nominal_sample_rate <= 0.0:
            return False
        bucket = (zlib.crc32(trace_id_str.encode("utf-8")) % 1000) / 1000.0
        return bucket < self.nominal_sample_rate

    def emit_decision_span(
        self,
        trace_id_str: str,
        tool_name: str,
        decision: str,
        mode: str,
        latency_ms: float,
        tier1_status: str,
        drift_score: float,
        reason: str,
        estimated_usd_saved: float,
        arguments: Dict[str, Any],
        tier2_degraded: bool = False,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Build redacted span payload and enqueue OTel span asynchronously via BatchSpanProcessor.
        Enforces pre-export PII redaction on ALL attributes, span_name, and metadata BEFORE
        spans enter BatchSpanProcessor queue. Never blocks the synchronous hot path.
        """
        safe_trace_id = redact_string(str(trace_id_str))
        safe_tool_name = redact_string(str(tool_name))
        safe_decision = redact_string(str(decision))
        safe_mode = redact_string(str(mode))
        safe_tier1_status = redact_string(str(tier1_status))
        safe_reason = redact_string(str(reason))
        safe_span_name = redact_string(f"traceops.guard.{safe_tool_name}")

        sampled = self._should_sample(safe_trace_id, safe_decision)
        safe_args = redact_payload(arguments) if sampled else {}
        safe_metadata = redact_payload(metadata) if metadata else {}

        if sampled:
            raw_attributes: Dict[str, Any] = {
                "traceops.trace_id": safe_trace_id,
                "traceops.tool_name": safe_tool_name,
                "traceops.decision": safe_decision,
                "traceops.mode": safe_mode,
                "traceops.latency_ms": float(latency_ms),
                "traceops.tier1_status": safe_tier1_status,
                "traceops.drift_score": float(drift_score),
                "traceops.tier2_degraded": bool(tier2_degraded),
                "traceops.reason": safe_reason,
                "traceops.usd_saved": float(estimated_usd_saved),
                "traceops.sampled": True,
            }
            for k, v in safe_metadata.items():
                attr_key = f"traceops.meta.{redact_string(str(k))}"
                raw_attributes[attr_key] = v if isinstance(v, (bool, int, float, str)) else str(v)

            safe_attributes = redact_payload(raw_attributes)

            with self.tracer.start_as_current_span(safe_span_name) as span:
                for attr_k, attr_v in safe_attributes.items():
                    span.set_attribute(attr_k, attr_v)

                if safe_decision == "HALT":
                    span.set_status(Status(StatusCode.ERROR, description=safe_reason))
                else:
                    span.set_status(Status(StatusCode.OK))

        return {
            "name": safe_span_name,
            "trace_id": safe_trace_id,
            "tool_name": safe_tool_name,
            "decision": safe_decision,
            "mode": safe_mode,
            "latency_ms": latency_ms,
            "drift_score": drift_score,
            "tier2_degraded": bool(tier2_degraded),
            "reason": safe_reason,
            "arguments": safe_args,
            "metadata": safe_metadata,
            "estimated_usd_saved": estimated_usd_saved,
            "sampled": sampled,
        }

    def get_recent_spans(self, limit: int = 50, flush: bool = True) -> List[Dict[str, Any]]:
        """Fetch spans from bounded ring buffer for dashboard/API inspection."""
        if flush:
            try:
                self.tracer_provider.force_flush(timeout_millis=min(500, self.export_timeout_millis))
            except Exception as exc:
                logger.debug("Span flush skipped: %s", exc)

        all_spans = self.span_exporter.get_finished_spans()
        recent = all_spans[-limit:] if len(all_spans) > limit else all_spans
        formatted: List[Dict[str, Any]] = []
        for s in recent:
            formatted.append(
                {
                    "name": s.name,
                    "attributes": dict(s.attributes) if s.attributes else {},
                    "status": s.status.status_code.name if s.status else "UNSET",
                    "duration_ms": (
                        (s.end_time - s.start_time) / 1_000_000
                        if s.end_time and s.start_time
                        else 0.0
                    ),
                }
            )
        return formatted

    def clear(self) -> None:
        """Flush pending queue and clear bounded memory ring buffer."""
        try:
            self.tracer_provider.force_flush(timeout_millis=200)
        except Exception as exc:
            logger.debug("Span flush during clear skipped: %s", exc)
        self.span_exporter.clear()
