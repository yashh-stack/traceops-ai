export const DEFAULT_API_URL =
  process.env.NEXT_PUBLIC_TRACEOPS_API_URL?.replace(/\/$/, "") ||
  "https://traceops-ai-engine-5l2wymqnga-el.a.run.app";

export type ExecutionMode = "shadow" | "enforce";
export type DecisionType = "ALLOW" | "WARN" | "SUSPEND_HITL" | "HALT";
export type SimulationScenario =
  | "normal_refund"
  | "runaway_loop"
  | "unauthorized_tool"
  | "high_stakes_hitl";

export interface HealthResponse {
  status: string;
  service: string;
  engine: string;
  mode: ExecutionMode;
  hot_path_budget_ms: number;
  active_trace_contexts: number;
}

export interface PolicyConfig {
  mode: ExecutionMode;
  max_identical_calls: number;
  max_cost_usd: number;
  max_tokens: number;
  drift_threshold: number;
  warn_threshold: number;
}

export interface SummaryResponse {
  status: string;
  mode: ExecutionMode;
  policy: PolicyConfig;
  totals: {
    evaluated: number;
    allowed: number;
    warned: number;
    suspended_hitl: number;
    halted: number;
    shadow_caught: number;
    total_simulated_usd_saved: number;
  };
  latency_ms: {
    p50: number;
    p95: number;
  };
  active_trace_contexts: number;
}

export interface CircuitEvent {
  trace_id: string;
  tool_name: string;
  decision: DecisionType;
  mode: ExecutionMode;
  action_taken: "HALTED" | "SUSPENDED" | "PROCEEDED";
  reason: string;
  tier?: "Tier 1" | "Tier 2";
  tier1_status?: string;
  tier1_rule?: string | null;
  drift_score: number;
  estimated_usd_saved: number;
  total_simulated_usd_saved?: number;
  latency_ms: number;
  timestamp_ms?: number;
}

export interface SimulateResponse {
  status: string;
  scenario: SimulationScenario;
  trace_id: string;
  halted: boolean;
  events: CircuitEvent[];
  latest: CircuitEvent | null;
}

export class ApiRequestError extends Error {
  status: number;
  code: string;

  constructor(status: number, code: string, message: string) {
    super(message);
    this.status = status;
    this.code = code;
  }
}

export async function fetchHealth(
  baseUrl: string
): Promise<{ data: HealthResponse; rttMs: number }> {
  const start = performance.now();
  const res = await fetch(`${baseUrl}/health`, {
    method: "GET",
    cache: "no-store",
    signal: AbortSignal.timeout(8000),
  });
  const rttMs = Math.round(performance.now() - start);
  if (!res.ok) {
    throw new ApiRequestError(res.status, "HEALTH_FAILED", `HTTP ${res.status}`);
  }
  const data = (await res.json()) as HealthResponse;
  return { data, rttMs };
}

export async function fetchSummary(baseUrl: string): Promise<SummaryResponse> {
  const res = await fetch(`${baseUrl}/v1/summary`, {
    method: "GET",
    cache: "no-store",
    signal: AbortSignal.timeout(8000),
  });
  if (!res.ok) {
    throw new ApiRequestError(res.status, "SUMMARY_FAILED", `HTTP ${res.status}`);
  }
  return (await res.json()) as SummaryResponse;
}

export async function patchPolicy(
  baseUrl: string,
  patch: Partial<PolicyConfig>,
  adminKey?: string
): Promise<{ status: string; policy: PolicyConfig }> {
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
  };
  if (adminKey?.trim()) {
    headers["X-TraceOps-Admin-Key"] = adminKey.trim();
  }
  const res = await fetch(`${baseUrl}/v1/policy`, {
    method: "PATCH",
    headers,
    body: JSON.stringify(patch),
    signal: AbortSignal.timeout(8000),
  });
  const body = await res.json().catch(() => ({}));
  if (!res.ok) {
    throw new ApiRequestError(
      res.status,
      body.error || "POLICY_UPDATE_FAILED",
      body.message || `Policy update failed (HTTP ${res.status})`
    );
  }
  return body as { status: string; policy: PolicyConfig };
}

export async function simulateAttack(
  baseUrl: string,
  scenario: SimulationScenario
): Promise<SimulateResponse> {
  const res = await fetch(`${baseUrl}/v1/simulate-attack`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ scenario }),
    signal: AbortSignal.timeout(8000),
  });
  const body = await res.json().catch(() => ({}));
  if (!res.ok) {
    throw new ApiRequestError(
      res.status,
      body.error || "SIMULATION_FAILED",
      body.message || `Simulation failed (HTTP ${res.status})`
    );
  }
  return body as SimulateResponse;
}

export function getStreamUrl(baseUrl: string): string {
  return `${baseUrl}/v1/events/stream`;
}
