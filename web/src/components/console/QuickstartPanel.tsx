"use client";

import { useState } from "react";
import { CopyCommand } from "@/components/CopyCommand";

const SDK_SNIPPET = `from traceops import guard

@guard(mode="shadow", max_cost_usd=0.50, scenario="incident_triage")
def fetch_pod_logs(pod: str) -> str:
    return f"logs:{pod}"`;

interface QuickstartPanelProps {
  apiUrl: string;
  connected: boolean;
  rttMs: number | null;
}

export function QuickstartPanel({ apiUrl, connected, rttMs }: QuickstartPanelProps) {
  const [copiedCode, setCopiedCode] = useState(false);

  async function copySnippet() {
    try {
      await navigator.clipboard.writeText(SDK_SNIPPET);
      setCopiedCode(true);
      setTimeout(() => setCopiedCode(false), 1800);
    } catch {
      setCopiedCode(false);
    }
  }

  return (
    <section className="rounded-xl border border-zinc-800 bg-zinc-900/50 p-5">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <h2 className="text-sm font-semibold text-white">2-Minute Quickstart</h2>
          <p className="mt-0.5 text-xs text-zinc-400">
            Wrap any agent tool in 5 lines. Starts in zero-risk SHADOW mode.
          </p>
        </div>
        <div className="inline-flex items-center gap-2 rounded-md border border-zinc-800 bg-zinc-950 px-2.5 py-1 font-mono text-xs">
          <span
            className={`h-2 w-2 rounded-full ${
              connected ? "bg-emerald-400" : "bg-amber-400"
            }`}
            aria-hidden="true"
          />
          <span className={connected ? "text-emerald-400" : "text-amber-300"}>
            {connected ? `CONNECTED · ${rttMs ?? 0} ms` : "STANDBY / COLD-START"}
          </span>
        </div>
      </div>

      <div className="mt-4">
        <CopyCommand command="pip install traceops-ai" />
      </div>

      <div className="mt-3 rounded-lg border border-zinc-800 bg-zinc-950 p-3.5">
        <div className="mb-2 flex items-center justify-between">
          <span className="font-mono text-xs text-zinc-500">agent_guard.py</span>
          <button
            type="button"
            onClick={copySnippet}
            className="rounded border border-zinc-800 bg-zinc-900 px-2 py-0.5 font-mono text-xs text-zinc-300 transition hover:border-zinc-700 hover:text-white"
          >
            {copiedCode ? "Copied" : "Copy snippet"}
          </button>
        </div>
        <pre className="overflow-x-auto font-mono text-xs leading-relaxed text-zinc-200">
          <code>{SDK_SNIPPET}</code>
        </pre>
      </div>

      <div className="mt-3 flex flex-wrap items-center justify-between gap-2 border-t border-zinc-800/80 pt-3 font-mono text-xs text-zinc-500">
        <span>Endpoint</span>
        <span className="truncate text-zinc-300">{apiUrl}</span>
      </div>
    </section>
  );
}
