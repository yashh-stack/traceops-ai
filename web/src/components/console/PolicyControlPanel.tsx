"use client";

import type { ExecutionMode, SummaryResponse } from "@/lib/api";

interface PolicyControlPanelProps {
  mode: ExecutionMode;
  summary: SummaryResponse | null;
  adminKey: string;
  onAdminKeyChange: (val: string) => void;
  updating: boolean;
  error: string | null;
  onToggleMode: (nextMode: ExecutionMode) => void;
}

export function PolicyControlPanel({
  mode,
  summary,
  adminKey,
  onAdminKeyChange,
  updating,
  error,
  onToggleMode,
}: PolicyControlPanelProps) {
  const shadowCaught = summary?.totals.shadow_caught ?? 0;
  const usdSaved = summary?.totals.total_simulated_usd_saved ?? 0;
  const evaluated = summary?.totals.evaluated ?? 0;
  const p95 = summary?.latency_ms.p95 ?? 0;

  return (
    <section className="rounded-xl border border-zinc-800 bg-zinc-900/50 p-5">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <h2 className="text-sm font-semibold text-white">Policy Execution Mode</h2>
          <p className="mt-0.5 text-xs text-zinc-400">
            Audit counterfactual savings in SHADOW before flipping to blocking ENFORCE.
          </p>
        </div>

        <div
          role="group"
          aria-label="Execution mode toggle"
          className="inline-flex rounded-lg border border-zinc-800 bg-zinc-950 p-1"
        >
          <button
            type="button"
            disabled={updating}
            onClick={() => onToggleMode("shadow")}
            className={`rounded-md px-3 py-1.5 font-mono text-xs font-semibold transition ${
              mode === "shadow"
                ? "bg-amber-400 text-zinc-950"
                : "text-zinc-400 hover:text-white"
            }`}
          >
            SHADOW
          </button>
          <button
            type="button"
            disabled={updating}
            onClick={() => onToggleMode("enforce")}
            className={`rounded-md px-3 py-1.5 font-mono text-xs font-semibold transition ${
              mode === "enforce"
                ? "bg-emerald-500 text-zinc-950"
                : "text-zinc-400 hover:text-white"
            }`}
          >
            ENFORCE
          </button>
        </div>
      </div>

      <div className="mt-4 grid grid-cols-3 gap-3">
        <div className="rounded-lg border border-zinc-800 bg-zinc-950 p-3">
          <div className="font-mono text-[11px] text-zinc-500">Shadow Caught</div>
          <div className="mt-1 font-mono text-lg font-semibold text-amber-300">
            {shadowCaught}
          </div>
        </div>
        <div className="rounded-lg border border-zinc-800 bg-zinc-950 p-3">
          <div className="font-mono text-[11px] text-zinc-500">USD Saved</div>
          <div className="mt-1 font-mono text-lg font-semibold text-emerald-400">
            ${usdSaved.toFixed(2)}
          </div>
        </div>
        <div className="rounded-lg border border-zinc-800 bg-zinc-950 p-3">
          <div className="font-mono text-[11px] text-zinc-500">Live p95 / Steps</div>
          <div className="mt-1 font-mono text-lg font-semibold text-white">
            {p95.toFixed(2)} ms <span className="text-xs text-zinc-500">/ {evaluated}</span>
          </div>
        </div>
      </div>

      <div className="mt-4 flex flex-col gap-1.5">
        <label htmlFor="traceops-admin-key" className="font-mono text-[11px] text-zinc-400">
          Admin Key (required for production PATCH /v1/policy · stored in sessionStorage)
        </label>
        <input
          id="traceops-admin-key"
          type="password"
          value={adminKey}
          onChange={(e) => onAdminKeyChange(e.target.value)}
          placeholder="X-TraceOps-Admin-Key (optional in dev)"
          className="w-full rounded-lg border border-zinc-800 bg-zinc-950 px-3 py-2 font-mono text-xs text-zinc-100 placeholder:text-zinc-600 focus:border-emerald-500 focus:outline-none"
        />
      </div>

      {error && (
        <div
          role="alert"
          className="mt-3 rounded-lg border border-rose-500/40 bg-rose-950/40 px-3 py-2 font-mono text-xs text-rose-200"
        >
          {error}
        </div>
      )}
    </section>
  );
}
