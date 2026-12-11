"use client";

import type { CircuitEvent, SimulationScenario } from "@/lib/api";

interface LiveEventFeedProps {
  events: CircuitEvent[];
  sseStatus: "connecting" | "live" | "reconnecting" | "offline";
  simulating: SimulationScenario | null;
  simError: string | null;
  onSimulate: (scenario: SimulationScenario) => void;
}

const DECISION_STYLES: Record<string, string> = {
  ALLOW: "border-emerald-500/30 bg-emerald-500/10 text-emerald-300",
  WARN: "border-amber-500/30 bg-amber-500/10 text-amber-300",
  SUSPEND_HITL: "border-rose-500/40 bg-rose-500/15 text-rose-300",
  HALT: "border-rose-500/50 bg-rose-500/20 text-rose-200",
};

const SSE_BADGE: Record<LiveEventFeedProps["sseStatus"], { dot: string; text: string }> = {
  live: { dot: "bg-emerald-400", text: "LIVE SSE" },
  connecting: { dot: "bg-amber-400", text: "CONNECTING" },
  reconnecting: { dot: "bg-amber-400", text: "RECONNECTING" },
  offline: { dot: "bg-rose-500", text: "OFFLINE" },
};

export function LiveEventFeed({
  events,
  sseStatus,
  simulating,
  simError,
  onSimulate,
}: LiveEventFeedProps) {
  const badge = SSE_BADGE[sseStatus];

  return (
    <section className="flex flex-col rounded-xl border border-zinc-800 bg-zinc-900/50 p-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <div className="flex items-center gap-2.5">
            <h2 className="text-sm font-semibold text-white">Live Circuit-Breaker Stream</h2>
            <span className="inline-flex items-center gap-1.5 rounded border border-zinc-800 bg-zinc-950 px-2 py-0.5 font-mono text-[11px] text-zinc-300">
              <span className={`h-1.5 w-1.5 rounded-full ${badge.dot}`} aria-hidden="true" />
              {badge.text}
            </span>
          </div>
          <p className="mt-0.5 text-xs text-zinc-400">
            Zero-PII scrubbed decisions pushed over SSE (`&lt;15 ms` CPU hot-path SLO).
          </p>
        </div>

        <button
          type="button"
          disabled={simulating !== null}
          onClick={() => onSimulate("runaway_loop")}
          className="rounded-lg bg-rose-500 px-3.5 py-2 text-xs font-semibold text-white transition hover:bg-rose-400 disabled:cursor-not-allowed disabled:opacity-60"
        >
          {simulating === "runaway_loop" ? "Firing Loop..." : "Trigger Rogue Agent Loop"}
        </button>
      </div>

      <div className="mt-3 flex flex-wrap gap-2">
        <button
          type="button"
          disabled={simulating !== null}
          onClick={() => onSimulate("normal_refund")}
          className="rounded-md border border-zinc-800 bg-zinc-950 px-2.5 py-1 font-mono text-xs text-zinc-300 transition hover:border-zinc-700 hover:text-white disabled:opacity-50"
        >
          {simulating === "normal_refund" ? "Running..." : "Normal Refund"}
        </button>
        <button
          type="button"
          disabled={simulating !== null}
          onClick={() => onSimulate("unauthorized_tool")}
          className="rounded-md border border-zinc-800 bg-zinc-950 px-2.5 py-1 font-mono text-xs text-zinc-300 transition hover:border-zinc-700 hover:text-white disabled:opacity-50"
        >
          {simulating === "unauthorized_tool" ? "Running..." : "Unauthorized Tool"}
        </button>
        <button
          type="button"
          disabled={simulating !== null}
          onClick={() => onSimulate("high_stakes_hitl")}
          className="rounded-md border border-zinc-800 bg-zinc-950 px-2.5 py-1 font-mono text-xs text-zinc-300 transition hover:border-zinc-700 hover:text-white disabled:opacity-50"
        >
          {simulating === "high_stakes_hitl" ? "Running..." : "High-Stakes HITL ($2,500)"}
        </button>
      </div>

      {simError && (
        <div
          role="alert"
          className="mt-3 rounded-lg border border-rose-500/40 bg-rose-950/40 px-3.5 py-2.5 font-mono text-xs text-rose-200"
        >
          {simError}
        </div>
      )}

      <div className="mt-4 flex-1 space-y-2.5">
        {events.length === 0 ? (
          <div className="rounded-lg border border-dashed border-zinc-800 bg-zinc-950/60 px-4 py-10 text-center">
            <p className="text-sm font-medium text-zinc-300">No circuit-breaker events yet</p>
            <p className="mt-1 text-xs text-zinc-500">
              Click <span className="font-mono text-zinc-300">Trigger Rogue Agent Loop</span> above
              to fire a live 3-step loop against Cloud Run.
            </p>
          </div>
        ) : (
          events.map((ev, idx) => {
            const decisionClass = DECISION_STYLES[ev.decision] ?? DECISION_STYLES.ALLOW;
            const tierLabel =
              ev.tier ?? (ev.tier1_status === "FAIL" ? "Tier 1" : "Tier 2");
            const sloPct = Math.min(100, Math.max(2, (ev.latency_ms / 15) * 100));
            const timeLabel = ev.timestamp_ms
              ? new Date(ev.timestamp_ms).toLocaleTimeString([], {
                  hour12: false,
                  hour: "2-digit",
                  minute: "2-digit",
                  second: "2-digit",
                })
              : "--:--:--";

            return (
              <div
                key={`${ev.trace_id}-${ev.timestamp_ms ?? idx}-${idx}`}
                className="rounded-lg border border-zinc-800/90 bg-zinc-950 p-3.5"
              >
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div className="flex flex-wrap items-center gap-2">
                    <span
                      className={`rounded border px-2 py-0.5 font-mono text-[11px] font-semibold ${decisionClass}`}
                    >
                      {ev.decision}
                    </span>
                    <span className="rounded border border-zinc-800 bg-zinc-900 px-2 py-0.5 font-mono text-[11px] text-zinc-300">
                      {tierLabel}
                    </span>
                    <span className="font-mono text-xs font-medium text-white">
                      {ev.tool_name}
                    </span>
                    <span className="font-mono text-[11px] text-zinc-500">
                      {ev.mode.toUpperCase()}
                    </span>
                  </div>

                  <div className="flex items-center gap-3 font-mono text-xs">
                    <span className="text-emerald-400">
                      {ev.latency_ms.toFixed(3)} ms
                    </span>
                    {ev.estimated_usd_saved > 0 && (
                      <span className="text-amber-300">
                        +${ev.estimated_usd_saved.toFixed(2)} saved
                      </span>
                    )}
                  </div>
                </div>

                <p className="mt-2 text-xs leading-relaxed text-zinc-300">{ev.reason}</p>

                <div className="mt-2.5 flex flex-wrap items-center justify-between gap-3 text-[11px] font-mono text-zinc-500">
                  <div className="flex items-center gap-3">
                    <span>{timeLabel}</span>
                    <span>trace:{ev.trace_id.slice(0, 12)}</span>
                    <span>drift:{ev.drift_score.toFixed(3)}</span>
                  </div>
                  <div className="flex items-center gap-2">
                    <span>15 ms SLO</span>
                    <div className="h-1.5 w-20 overflow-hidden rounded-full bg-zinc-800">
                      <div
                        className={`h-full rounded-full ${
                          ev.latency_ms <= 15 ? "bg-emerald-400" : "bg-rose-500"
                        }`}
                        style={{ width: `${sloPct}%` }}
                      />
                    </div>
                  </div>
                </div>
              </div>
            );
          })
        )}
      </div>
    </section>
  );
}
