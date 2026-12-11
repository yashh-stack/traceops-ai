#!/usr/bin/env bash
# TraceOps AI Single-Container Entrypoint
# Boots FastAPI on 127.0.0.1:8000 in background, waits for health check,
# and starts Streamlit public dashboard on ${PORT:-8080}

set -euo pipefail

echo "=========================================================="
echo "⚡ Starting TraceOps AI Engine & Jury Dashboard"
echo "=========================================================="

cleanup() {
    echo "Shutting down TraceOps services..."
    if [ -n "${STREAMLIT_PID:-}" ] && kill -0 "${STREAMLIT_PID}" 2>/dev/null; then
        kill -TERM "${STREAMLIT_PID}" 2>/dev/null || true
    fi
    if [ -n "${FASTAPI_PID:-}" ] && kill -0 "${FASTAPI_PID}" 2>/dev/null; then
        kill -TERM "${FASTAPI_PID}" 2>/dev/null || true
    fi
    wait 2>/dev/null || true
}
trap cleanup SIGTERM SIGINT

# 1. Start FastAPI proxy daemon in background
echo "[1/3] Starting FastAPI proxy on 127.0.0.1:8000..."
uvicorn traceops.api:app --host 127.0.0.1 --port 8000 --workers 1 --timeout-keep-alive 5 &
FASTAPI_PID=$!

# 2. Wait for FastAPI health endpoint (fail fast if process dies or timeout exceeded)
echo "[2/3] Waiting for FastAPI proxy to be healthy..."
FASTAPI_READY=0
for _ in $(seq 1 50); do
    if ! kill -0 "${FASTAPI_PID}" 2>/dev/null; then
        echo "❌ FastAPI Proxy process exited prematurely"
        exit 1
    fi
    if curl -s -f "http://127.0.0.1:8000/health" > /dev/null 2>&1; then
        echo "✅ FastAPI Proxy is healthy on 127.0.0.1:8000"
        FASTAPI_READY=1
        break
    fi
    sleep 0.2
done

if [ "${FASTAPI_READY}" -ne 1 ]; then
    echo "❌ FastAPI Proxy failed health check within 10s"
    cleanup
    exit 1
fi

# 3. Launch Streamlit on Cloud Run public port while keeping signal trap active
PORT="${PORT:-8080}"
echo "[3/3] Launching Streamlit Jury Control Room on port ${PORT}..."
streamlit run dashboard/app.py \
    --server.port "${PORT}" \
    --server.address 0.0.0.0 \
    --server.headless true \
    --browser.gatherUsageStats false &
STREAMLIT_PID=$!
wait "${STREAMLIT_PID}"
