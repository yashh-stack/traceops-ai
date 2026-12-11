#!/usr/bin/env bash
# TraceOps AI Single-Process Cloud Run Entrypoint
# Serves FastAPI engine & SSE control-plane endpoints directly on 0.0.0.0:${PORT:-8080}

set -euo pipefail

PORT="${PORT:-8080}"
echo "=========================================================="
echo "Starting TraceOps AI Deterministic Circuit-Breaker API"
echo "Listening on 0.0.0.0:${PORT}"
echo "=========================================================="

exec uvicorn traceops.api:app \
    --host 0.0.0.0 \
    --port "${PORT}" \
    --workers 1 \
    --timeout-keep-alive 5
