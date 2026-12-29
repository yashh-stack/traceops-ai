"""Minimal reproducible SHADOW-mode quickstart for TraceOps AI."""
from traceops import guard


@guard(
    mode="shadow",
    max_identical_calls=3,
    max_cost_usd=0.50,
    scenario="incident_triage",
    step_cost_usd=0.05,
)
def fetch_pod_logs(pod: str) -> str:
    """Simulated agent tool call guarded in SHADOW mode."""
    return f"logs:{pod}"


if __name__ == "__main__":
    for i in range(4):
        result = fetch_pod_logs("payments-api-7f9b")
        print(f"Call {i + 1}: {result}")
    print("SHADOW mode completed without blocking; runaway loop logged for audit.")
