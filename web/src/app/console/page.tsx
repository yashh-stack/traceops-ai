"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import Link from "next/link";
import {
  DEFAULT_API_URL,
  fetchHealth,
  fetchSummary,
  getStreamUrl,
  patchPolicy,
  simulateAttack,
  type CircuitEvent,
  type ExecutionMode,
  type PolicyConfig,
  type SimulationScenario,
  type SummaryResponse,
} from "@/lib/api";
import { QuickstartPanel } from "@/components/console/QuickstartPanel";
import { LiveEventFeed } from "@/components/console/LiveEventFeed";
import { PolicyControlPanel } from "@/components/console/PolicyControlPanel";
import { CalibrationSliders } from "@/components/console/CalibrationSliders";

const FALLBACK_POLICY: PolicyConfig = {
  mode: "enforce",
  max_identical_calls: 3,
  max_cost_usd: 0.5,
  max_tokens: 25000,
  drift_threshold: 0.55,
  warn_threshold: 0.4,
};

export default function ConsolePage() {
  const [apiUrl] = useState<string>(DEFAULT_API_URL);
  const [connected, setConnected] = useState(false);
  const [rttMs, setRttMs] = useState<number | null>(null);
  const [connError, setConnError] = useState<string | null>(null);

  const [summary, setSummary] = useState<SummaryResponse | null>(null);
  const [activePolicy, setActivePolicy] = useState<PolicyConfig>(FALLBACK_POLICY);
  const [draftPolicy, setDraftPolicy] = useState<PolicyConfig>(FALLBACK_POLICY);
  const [policyDirty, setPolicyDirty] = useState(false);

  const [adminKey, setAdminKey] = useState("");
  const [policyUpdating, setPolicyUpdating] = useState(false);
  const [policyError, setPolicyError] = useState<string | null>(null);

  const [events, setEvents] = useState<CircuitEvent[]>([]);
  const [sseStatus, setSseStatus] = useState<
    "connecting" | "live" | "reconnecting" | "offline"
  >("connecting");
  const [simulating, setSimulating] = useState<SimulationScenario | null>(null);
  const [simError, setSimError] = useState<string | null>(null);

  const dirtyRef = useRef(policyDirty);
  dirtyRef.current = policyDirty;

  useEffect(() => {
    try {
      const saved = window.sessionStorage.getItem("traceops_admin_key");
      if (saved) setAdminKey(saved);
    } catch {
      // sessionStorage unavailable
    }
  }, []);

  const handleAdminKeyChange = (val: string) => {
    setAdminKey(val);
    try {
      if (val) {
        window.sessionStorage.setItem("traceops_admin_key", val);
      } else {
        window.sessionStorage.removeItem("traceops_admin_key");
      }
    } catch {
      // ignore
    }
  };

  const refreshState = useCallback(async () => {
    try {
      const [{ rttMs: measuredRtt }, sum] = await Promise.all([
        fetchHealth(apiUrl),
        fetchSummary(apiUrl),
      ]);
      setConnected(true);
      setRttMs(measuredRtt);
      setConnError(null);
      setSummary(sum);
      setActivePolicy(sum.policy);
      if (!dirtyRef.current) {
        setDraftPolicy(sum.policy);
      }
    } catch (err) {
      setConnected(false);
      setRttMs(null);
      setConnError(
        err instanceof Error
          ? `Engine standby or unreachable (${err.message}). Cloud Run cold-start may take a few seconds.`
          : "Engine unreachable."
      );
    }
  }, [apiUrl]);

  useEffect(() => {
    refreshState();
    const timer = window.setInterval(refreshState, 15000);
    return () => window.clearInterval(timer);
  }, [refreshState]);

  useEffect(() => {
    let es: EventSource | null = null;
    let reconnectTimer: number | null = null;
    let disposed = false;
    let backoffMs = 1500;

    const connectSse = () => {
      if (disposed) return;
      setSseStatus((prev) => (prev === "offline" ? "reconnecting" : "connecting"));
      es = new EventSource(getStreamUrl(apiUrl));

      es.onopen = () => {
        if (disposed) return;
        backoffMs = 1500;
        setSseStatus("live");
      };

      es.addEventListener("step", (msg) => {
        if (disposed) return;
        try {
          const parsed = JSON.parse((msg as MessageEvent).data) as CircuitEvent;
          setEvents((prev) => [parsed, ...prev].slice(0, 50));
          setSseStatus("live");
        } catch {
          // ignore malformed frame
        }
      });

      es.onerror = () => {
        if (disposed) return;
        es?.close();
        setSseStatus("reconnecting");
        reconnectTimer = window.setTimeout(() => {
          backoffMs = Math.min(8000, backoffMs * 2);
          connectSse();
        }, backoffMs);
      };
    };

    connectSse();

    return () => {
      disposed = true;
      if (reconnectTimer !== null) window.clearTimeout(reconnectTimer);
      es?.close();
    };
  }, [apiUrl]);

  const handleToggleMode = async (nextMode: ExecutionMode) => {
    setPolicyUpdating(true);
    setPolicyError(null);
    try {
      const res = await patchPolicy(apiUrl, { mode: nextMode }, adminKey);
      setActivePolicy(res.policy);
      setDraftPolicy((prev) => ({ ...prev, mode: res.policy.mode }));
      await refreshState();
    } catch (err) {
      setPolicyError(err instanceof Error ? err.message : "Failed to switch mode.");
    } finally {
      setPolicyUpdating(false);
    }
  };

  const handleApplyCalibration = async () => {
    setPolicyUpdating(true);
    setPolicyError(null);
    try {
      const res = await patchPolicy(
        apiUrl,
        {
          drift_threshold: draftPolicy.drift_threshold,
          warn_threshold: draftPolicy.warn_threshold,
          max_cost_usd: draftPolicy.max_cost_usd,
          max_tokens: draftPolicy.max_tokens,
          max_identical_calls: draftPolicy.max_identical_calls,
        },
        adminKey
      );
      setActivePolicy(res.policy);
      setDraftPolicy(res.policy);
      setPolicyDirty(false);
      await refreshState();
    } catch (err) {
      setPolicyError(err instanceof Error ? err.message : "Failed to apply policy.");
    } finally {
      setPolicyUpdating(false);
    }
  };

  const handleSimulate = async (scenario: SimulationScenario) => {
    setSimulating(scenario);
    setSimError(null);
    try {
      const res = await simulateAttack(apiUrl, scenario);
      // If SSE is delayed or reconnecting, optimistically prepend any events not yet seen
      if (res.events.length > 0 && sseStatus !== "live") {
        setEvents((prev) => [...res.events.slice().reverse(), ...prev].slice(0, 50));
      }
      await refreshState();
    } catch (err) {
      setSimError(err instanceof Error ? err.message : "Simulation failed.");
    } finally {
      setSimulating(null);
    }
  };

  return (
    <div className="min-h-screen bg-zinc-950 text-zinc-100">
      <header className="sticky top-0 z-30 border-b border-zinc-800/80 bg-zinc-950/90 backdrop-blur">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-3 px-4 py-3.5 sm:px-6">
          <div className="flex items-center gap-4">
            <Link
              href="/"
              className="flex items-center gap-2 font-mono text-sm font-semibold text-white"
            >
              <span className="h-2.5 w-2.5 rounded-full bg-emerald-400" aria-hidden="true" />
              traceops.ai
            </Link>
            <span className="text-zinc-700">/</span>
            <span className="font-mono text-xs text-zinc-300">Control Plane</span>
          </div>

          <div className="flex items-center gap-2.5">
            <span className="inline-flex items-center gap-1.5 rounded-md border border-zinc-800 bg-zinc-900 px-2.5 py-1 font-mono text-xs">
              <span
                className={`h-2 w-2 rounded-full ${
                  connected ? "bg-emerald-400" : "bg-amber-400"
                }`}
              />
              <span className={connected ? "text-emerald-400" : "text-amber-300"}>
                {connected ? `LIVE · ${rttMs ?? 0} ms` : "STANDBY"}
              </span>
            </span>

            <button
              type="button"
              onClick={refreshState}
              className="rounded-md border border-zinc-800 bg-zinc-900 px-2.5 py-1 font-mono text-xs text-zinc-300 transition hover:border-zinc-700 hover:text-white"
            >
              Refresh
            </button>
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-7xl px-4 py-6 sm:px-6">
        {connError && (
          <div
            role="status"
            className="mb-5 flex flex-wrap items-center justify-between gap-3 rounded-xl border border-amber-500/30 bg-amber-950/30 px-4 py-3 text-xs text-amber-200"
          >
            <span>{connError}</span>
            <button
              type="button"
              onClick={refreshState}
              className="rounded border border-amber-500/40 bg-amber-500/10 px-3 py-1 font-mono text-xs font-semibold text-amber-200 hover:bg-amber-500/20"
            >
              Wake &amp; Retry
            </button>
          </div>
        )}

        <div className="grid gap-6 lg:grid-cols-[1fr_1.35fr]">
          <div className="space-y-6">
            <QuickstartPanel apiUrl={apiUrl} connected={connected} rttMs={rttMs} />
            <PolicyControlPanel
              mode={activePolicy.mode}
              summary={summary}
              adminKey={adminKey}
              onAdminKeyChange={handleAdminKeyChange}
              updating={policyUpdating}
              error={policyError}
              onToggleMode={handleToggleMode}
            />
            <CalibrationSliders
              draft={draftPolicy}
              dirty={policyDirty}
              saving={policyUpdating}
              onChange={(next) => {
                setDraftPolicy(next);
                setPolicyDirty(true);
              }}
              onApply={handleApplyCalibration}
              onReset={() => {
                setDraftPolicy(activePolicy);
                setPolicyDirty(false);
              }}
            />
          </div>

          <LiveEventFeed
            events={events}
            sseStatus={sseStatus}
            simulating={simulating}
            simError={simError}
            onSimulate={handleSimulate}
          />
        </div>
      </main>
    </div>
  );
}
