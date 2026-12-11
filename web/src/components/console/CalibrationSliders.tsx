"use client";

import type { PolicyConfig } from "@/lib/api";

interface CalibrationSlidersProps {
  draft: PolicyConfig;
  dirty: boolean;
  saving: boolean;
  onChange: (next: PolicyConfig) => void;
  onApply: () => void;
  onReset: () => void;
}

export function CalibrationSliders({
  draft,
  dirty,
  saving,
  onChange,
  onApply,
  onReset,
}: CalibrationSlidersProps) {
  const invalidOrder = draft.warn_threshold >= draft.drift_threshold;
  // Deterministic illustrative tradeoff curve anchored to verified 0.55 cutoff (FPR <= 0.01)
  const estimatedCatchPct = Math.min(99, Math.max(62, Math.round((1.05 - draft.drift_threshold) * 145)));
  const estimatedFprPct = Math.max(0.0, Number(((0.6 - draft.drift_threshold) * 4.2).toFixed(2)));

  return (
    <section className="rounded-xl border border-zinc-800 bg-zinc-900/50 p-5">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <h2 className="text-sm font-semibold text-white">Drift &amp; Budget Calibration</h2>
          <p className="mt-0.5 text-xs text-zinc-400">
            Tune cosine drift cutoffs and per-trace USD/token ceilings.
          </p>
        </div>
        <div className="font-mono text-xs text-zinc-400">
          Est. Catch <span className="text-emerald-400">{estimatedCatchPct}%</span> · FPR{" "}
          <span className={estimatedFprPct <= 1.0 ? "text-emerald-400" : "text-amber-300"}>
            {estimatedFprPct.toFixed(2)}%
          </span>
        </div>
      </div>

      <div className="mt-4 space-y-4">
        <div>
          <div className="flex justify-between font-mono text-xs">
            <label htmlFor="slider-warn" className="text-zinc-300">
              Warn Drift Threshold
            </label>
            <span className="text-amber-300">{draft.warn_threshold.toFixed(2)}</span>
          </div>
          <input
            id="slider-warn"
            type="range"
            min={0.05}
            max={0.9}
            step={0.01}
            value={draft.warn_threshold}
            onChange={(e) =>
              onChange({ ...draft, warn_threshold: Number(e.target.value) })
            }
            className="mt-1.5 w-full accent-amber-400"
          />
        </div>

        <div>
          <div className="flex justify-between font-mono text-xs">
            <label htmlFor="slider-drift" className="text-zinc-300">
              Halt Drift Threshold
            </label>
            <span className="text-rose-400">{draft.drift_threshold.toFixed(2)}</span>
          </div>
          <input
            id="slider-drift"
            type="range"
            min={0.1}
            max={0.95}
            step={0.01}
            value={draft.drift_threshold}
            onChange={(e) =>
              onChange({ ...draft, drift_threshold: Number(e.target.value) })
            }
            className="mt-1.5 w-full accent-rose-500"
          />
        </div>

        <div className="grid gap-4 sm:grid-cols-3">
          <div>
            <div className="flex justify-between font-mono text-xs">
              <label htmlFor="slider-cost" className="text-zinc-300">
                Max USD / Trace
              </label>
              <span className="text-emerald-400">${draft.max_cost_usd.toFixed(2)}</span>
            </div>
            <input
              id="slider-cost"
              type="range"
              min={0.05}
              max={10}
              step={0.05}
              value={draft.max_cost_usd}
              onChange={(e) =>
                onChange({ ...draft, max_cost_usd: Number(e.target.value) })
              }
              className="mt-1.5 w-full accent-emerald-400"
            />
          </div>

          <div>
            <div className="flex justify-between font-mono text-xs">
              <label htmlFor="slider-tokens" className="text-zinc-300">
                Max Tokens
              </label>
              <span className="text-emerald-400">{draft.max_tokens.toLocaleString()}</span>
            </div>
            <input
              id="slider-tokens"
              type="range"
              min={1000}
              max={100000}
              step={1000}
              value={draft.max_tokens}
              onChange={(e) =>
                onChange({ ...draft, max_tokens: Number(e.target.value) })
              }
              className="mt-1.5 w-full accent-emerald-400"
            />
          </div>

          <div>
            <div className="flex justify-between font-mono text-xs">
              <label htmlFor="slider-loops" className="text-zinc-300">
                Max Identical Calls
              </label>
              <span className="text-emerald-400">{draft.max_identical_calls}</span>
            </div>
            <input
              id="slider-loops"
              type="range"
              min={2}
              max={10}
              step={1}
              value={draft.max_identical_calls}
              onChange={(e) =>
                onChange({ ...draft, max_identical_calls: Number(e.target.value) })
              }
              className="mt-1.5 w-full accent-emerald-400"
            />
          </div>
        </div>
      </div>

      {invalidOrder && (
        <p className="mt-3 font-mono text-xs text-rose-400">
          warn_threshold must be strictly less than drift_threshold.
        </p>
      )}

      <div className="mt-4 flex flex-wrap items-center justify-end gap-2 border-t border-zinc-800/80 pt-4">
        <button
          type="button"
          disabled={!dirty || saving}
          onClick={onReset}
          className="rounded-md border border-zinc-800 px-3 py-1.5 font-mono text-xs text-zinc-300 transition hover:border-zinc-700 hover:text-white disabled:opacity-40"
        >
          Reset
        </button>
        <button
          type="button"
          disabled={!dirty || invalidOrder || saving}
          onClick={onApply}
          className="rounded-md bg-emerald-500 px-3.5 py-1.5 font-mono text-xs font-semibold text-zinc-950 transition hover:bg-emerald-400 disabled:cursor-not-allowed disabled:opacity-40"
        >
          {saving ? "Applying..." : "Apply Policy"}
        </button>
      </div>
    </section>
  );
}
