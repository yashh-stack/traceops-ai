import Link from "next/link";
import { CopyCommand } from "@/components/CopyCommand";

const PYPI_PKG = "traceops-ai";
const LIVE_ENGINE_URL = "https://traceops-ai-engine-5l2wymqnga-el.a.run.app";
const GITHUB_URL = "https://github.com/yashh-stack/traceops-ai";

const TIERS = [
  {
    tier: "Tier 1 · CPU Hot-Path",
    latency: "0.0254 ms",
    unit: "p50 loop catch",
    description:
      "Deterministic finite-state guardrails execute synchronously before tool dispatch: bounded OrderedDict (4,096 hashes) loop interception, non-negative USD/token budget ceilings, and regex PII redaction.",
    detail: "0.0873 ms single-hop p95 · 0.3651 ms 5-hop p95",
  },
  {
    tier: "Tier 2 · Semantic Drift",
    latency: "0.1691 ms",
    unit: "p95 warm cache",
    description:
      "Lock-free cosine drift evaluation against atomic copy-on-write golden centroids. Supports fail_open_tier2=True for availability or strict fail-closed gating for destructive financial tools.",
    detail: "0.5055 ms p95 @ 200 RPS · 0.0000 FPR (alpha <= 0.01)",
  },
  {
    tier: "Tier 3 · OTLP Cold-Path",
    latency: "0 ms",
    unit: "hot-path overhead",
    description:
      "Pre-export PII redaction strips credentials, emails, and secrets before spans enter the async BatchSpanProcessor queue. Collector stalls or 50% packet drops never block agent execution.",
    detail: "-0.0122 ms p95 delta under 150 ms collector stall",
  },
];

const BENCHMARKS = [
  {
    metric: "Tier 1 Loop Interception (p50)",
    measured: "0.0254 ms",
    baseline: "0.0267 ms baseline",
    status: "PASS",
  },
  {
    metric: "Tier 1 Single-Hop Guard + PII (p95)",
    measured: "0.0873 ms",
    baseline: "< 1.0 ms",
    status: "PASS",
  },
  {
    metric: "Tier 1 5-Hop Multi-Agent Chain (p95)",
    measured: "0.3651 ms",
    baseline: "760 ms (5 x 152 ms GPU SLM)",
    status: "PASS",
  },
  {
    metric: "Tier 2 Warm-Cache Drift (p95)",
    measured: "0.1691 ms",
    baseline: "< 4.73 ms p95",
    status: "PASS",
  },
  {
    metric: "Tier 2 Concurrent Load @ 200 RPS (p95)",
    measured: "0.5055 ms",
    baseline: "< 4.73 ms p95",
    status: "PASS",
  },
  {
    metric: "Classification Macro F1 (240 trajectories)",
    measured: "0.9330",
    baseline: ">= 0.93",
    status: "PASS",
  },
  {
    metric: "False Positive Rate (FPR / alpha)",
    measured: "0.0000",
    baseline: "<= 0.01",
    status: "PASS",
  },
  {
    metric: "Sustained RSS Delta (5,000 unique calls)",
    measured: "+1.69 MB",
    baseline: "Bounded (4,096 call_history)",
    status: "PASS",
  },
  {
    metric: "Adversarial & Concurrency Test Suite",
    measured: "24/24",
    baseline: "100% pytest pass",
    status: "PASS",
  },
];

const PRICING_TIERS = [
  {
    name: "Open-Source SDK",
    price: "$0",
    cadence: "Apache 2.0",
    mode: "SHADOW mode",
    summary:
      "Full Tier 1/2/3 local runtime, deterministic loop and budget circuit breakers, pre-export PII redaction, and OTLP span emission.",
    items: [
      "pip installable Python 3.12+ SDK",
      "SHADOW telemetry & dry-run trip logging",
      "Self-hosted OpenTelemetry collector export",
    ],
  },
  {
    name: "14-Day Agent Reliability Audit",
    price: "$1,500",
    cadence: "one-time",
    mode: "SHADOW -> ENFORCE calibration",
    summary:
      "Hands-on instrumentation of your production agent trajectories, golden centroid calibration, and adversarial loop/budget stress testing.",
    items: [
      "Trajectory baseline & alpha <= 0.01 tuning",
      "Custom Tier 1 & Tier 2 policy thresholds",
      "Reproducible latency & F1 benchmark report",
    ],
  },
  {
    name: "Pro / Team ENFORCE",
    price: "$500-$2,000",
    cadence: "/mo",
    mode: "ENFORCE mode",
    summary:
      "Active circuit-breaker enforcement across multi-agent fleets with centralized policy distribution, drift alerts, and audit logs.",
    items: [
      "Live SHADOW -> ENFORCE state transitions",
      "Fail-closed gating for high-risk tools",
      "Dedicated OTLP ingestion & alerting",
    ],
  },
  {
    name: "Enterprise VPC Control Plane",
    price: "Custom",
    cadence: "annual",
    mode: "VPC / Air-gapped",
    summary:
      "Dedicated control plane deployed inside your GCP, AWS, or on-prem VPC with zero external data egress and custom SLA guarantees.",
    items: [
      "Zero-PII in-VPC deployment",
      "RBAC, SOC2/ISO audit trail export",
      "Custom hardware/runtime integration",
    ],
  },
];

export default function HomePage() {
  return (
    <div className="min-h-screen bg-zinc-950 text-zinc-100">
      <header className="sticky top-0 z-30 border-b border-zinc-800/80 bg-zinc-950/90 backdrop-blur">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-6 py-4">
          <a href="#" className="flex items-center gap-2.5 font-mono text-sm font-semibold tracking-tight text-white">
            <span className="inline-block h-2.5 w-2.5 rounded-full bg-emerald-400" aria-hidden="true" />
            traceops.ai
          </a>
          <nav className="hidden items-center gap-6 text-sm text-zinc-400 sm:flex">
            <a href="#architecture" className="transition hover:text-white">
              Architecture
            </a>
            <a href="#benchmarks" className="transition hover:text-white">
              Benchmarks
            </a>
            <a href="#pricing" className="transition hover:text-white">
              Pricing
            </a>
            <a href="#contact" className="transition hover:text-white">
              Founder &amp; Contact
            </a>
          </nav>
          <div className="flex items-center gap-3">
            <a
              href={GITHUB_URL}
              target="_blank"
              rel="noopener noreferrer"
              className="rounded-md border border-zinc-800 px-3 py-1.5 text-xs font-medium text-zinc-300 transition hover:border-zinc-700 hover:text-white"
            >
              GitHub
            </a>
            <Link
              href="/console/"
              className="rounded-md bg-emerald-500 px-3 py-1.5 text-xs font-semibold text-zinc-950 transition hover:bg-emerald-400"
            >
              Control Plane
            </Link>
          </div>
        </div>
      </header>

      <main>
        {/* Section 1: Hero */}
        <section className="border-b border-zinc-900">
          <div className="mx-auto max-w-6xl px-6 py-20 sm:py-28">
            <div className="mb-6 inline-flex items-center gap-2 rounded-full border border-zinc-800 bg-zinc-900/70 px-3 py-1 font-mono text-xs text-zinc-300">
              <span className="text-emerald-400">SHADOW -&gt; ENFORCE</span>
              <span className="text-zinc-600">|</span>
              <span>Apache 2.0 · Python 3.12+</span>
            </div>

            <h1 className="max-w-4xl text-4xl font-semibold tracking-tight text-white sm:text-5xl lg:text-6xl">
              Deterministic Circuit Breakers for Production AI Agents
            </h1>

            <p className="mt-6 max-w-2xl text-lg leading-relaxed text-zinc-300 sm:text-xl">
              LLMs advise. The deterministic state machine decides.
            </p>

            <div className="mt-8">
              <CopyCommand command={`pip install ${PYPI_PKG}`} />
            </div>

            <div className="mt-8 flex flex-wrap items-center gap-4">
              <Link
                href="/console/"
                className="inline-flex items-center justify-center rounded-lg bg-emerald-500 px-5 py-3 text-sm font-semibold text-zinc-950 transition hover:bg-emerald-400"
              >
                Open Control Plane
              </Link>
              <a
                href={LIVE_ENGINE_URL}
                target="_blank"
                rel="noopener noreferrer"
                className="inline-flex items-center justify-center rounded-lg border border-zinc-700 bg-zinc-900 px-5 py-3 text-sm font-semibold text-zinc-100 transition hover:border-zinc-600 hover:bg-zinc-800"
              >
                API Health
              </a>
              <a
                href={GITHUB_URL}
                target="_blank"
                rel="noopener noreferrer"
                className="inline-flex items-center justify-center rounded-lg border border-zinc-800 bg-zinc-950 px-5 py-3 text-sm font-semibold text-zinc-300 transition hover:border-zinc-700 hover:text-white"
              >
                GitHub
              </a>
            </div>
          </div>
        </section>

        {/* Section 2: 3-Tier Runtime Architecture */}
        <section id="architecture" className="border-b border-zinc-900">
          <div className="mx-auto max-w-6xl px-6 py-20">
            <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-end">
              <div>
                <p className="font-mono text-xs uppercase tracking-wider text-emerald-400">
                  3-Tier Runtime Architecture
                </p>
                <h2 className="mt-2 text-2xl font-semibold tracking-tight text-white sm:text-3xl">
                  Sub-Millisecond CPU Guardrails vs. 152 ms GPU SLMs
                </h2>
              </div>
              <div className="rounded-lg border border-zinc-800 bg-zinc-900/60 px-4 py-2.5 font-mono text-xs text-zinc-300">
                5-hop chain: <span className="text-emerald-400">0.3651 ms</span> p95 vs{" "}
                <span className="text-amber-400">760 ms</span> GPU SLM (2,081.5x faster)
              </div>
            </div>

            <div className="mt-10 grid gap-6 md:grid-cols-3">
              {TIERS.map((item) => (
                <div
                  key={item.tier}
                  className="flex flex-col justify-between rounded-xl border border-zinc-800 bg-zinc-900/40 p-6"
                >
                  <div>
                    <div className="font-mono text-xs text-zinc-400">{item.tier}</div>
                    <div className="mt-3 flex items-baseline gap-2">
                      <span className="font-mono text-3xl font-semibold text-white">
                        {item.latency}
                      </span>
                      <span className="font-mono text-xs text-emerald-400">{item.unit}</span>
                    </div>
                    <p className="mt-4 text-sm leading-relaxed text-zinc-300">
                      {item.description}
                    </p>
                  </div>
                  <div className="mt-6 border-t border-zinc-800/80 pt-4 font-mono text-xs text-zinc-400">
                    {item.detail}
                  </div>
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* Section 3: Verified Benchmark Table */}
        <section id="benchmarks" className="border-b border-zinc-900">
          <div className="mx-auto max-w-6xl px-6 py-20">
            <p className="font-mono text-xs uppercase tracking-wider text-emerald-400">
              Verified Benchmark Suite
            </p>
            <h2 className="mt-2 text-2xl font-semibold tracking-tight text-white sm:text-3xl">
              Reproducible Latency, Accuracy, and Memory Profile
            </h2>
            <p className="mt-3 max-w-2xl text-sm text-zinc-400">
              Measured directly from <code className="text-zinc-200">BENCHMARK_REPORT.md</code> across
              10,000 synthetic multi-hop chains, 240 labeled trajectories, and 5,000 sustained unique
              requests at 200 RPS.
            </p>

            <div className="mt-8 overflow-x-auto rounded-xl border border-zinc-800 bg-zinc-900/30">
              <table className="w-full border-collapse text-left text-sm">
                <thead>
                  <tr className="border-b border-zinc-800 bg-zinc-900/80 font-mono text-xs uppercase text-zinc-400">
                    <th className="px-5 py-3.5 font-medium">Benchmark</th>
                    <th className="px-5 py-3.5 font-medium">Measured</th>
                    <th className="px-5 py-3.5 font-medium">Target / Baseline</th>
                    <th className="px-5 py-3.5 font-medium">Status</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-zinc-800/80">
                  {BENCHMARKS.map((row) => (
                    <tr key={row.metric} className="hover:bg-zinc-900/50">
                      <td className="px-5 py-3.5 font-medium text-zinc-200">{row.metric}</td>
                      <td className="px-5 py-3.5 font-mono font-semibold text-white">
                        {row.measured}
                      </td>
                      <td className="px-5 py-3.5 font-mono text-xs text-zinc-400">
                        {row.baseline}
                      </td>
                      <td className="px-5 py-3.5 font-mono text-xs font-semibold text-emerald-400">
                        {row.status}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </section>

        {/* Section 4: Pricing & Licensing */}
        <section id="pricing" className="border-b border-zinc-900">
          <div className="mx-auto max-w-6xl px-6 py-20">
            <p className="font-mono text-xs uppercase tracking-wider text-emerald-400">
              Pricing &amp; Licensing
            </p>
            <h2 className="mt-2 text-2xl font-semibold tracking-tight text-white sm:text-3xl">
              Start in SHADOW Mode. Upgrade to ENFORCE.
            </h2>

            <div className="mt-10 grid gap-6 md:grid-cols-2 lg:grid-cols-4">
              {PRICING_TIERS.map((tier) => (
                <div
                  key={tier.name}
                  className="flex flex-col justify-between rounded-xl border border-zinc-800 bg-zinc-900/40 p-6"
                >
                  <div>
                    <div className="font-mono text-xs text-emerald-400">{tier.mode}</div>
                    <h3 className="mt-2 text-lg font-semibold text-white">{tier.name}</h3>
                    <div className="mt-3 flex items-baseline gap-1.5">
                      <span className="font-mono text-2xl font-semibold text-white">
                        {tier.price}
                      </span>
                      <span className="font-mono text-xs text-zinc-400">{tier.cadence}</span>
                    </div>
                    <p className="mt-3 text-sm leading-relaxed text-zinc-400">{tier.summary}</p>
                  </div>

                  <ul className="mt-6 space-y-2 border-t border-zinc-800/80 pt-4 text-xs text-zinc-300">
                    {tier.items.map((item) => (
                      <li key={item} className="flex items-start gap-2">
                        <span className="mt-0.5 text-emerald-400">-</span>
                        <span>{item}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              ))}
            </div>
          </div>
        </section>
      </main>

      {/* Section 5: Founder & Contact Footer */}
      <footer id="contact" className="bg-zinc-950">
        <div className="mx-auto max-w-6xl px-6 py-16">
          <div className="grid gap-10 md:grid-cols-3">
            <div>
              <div className="font-mono text-xs uppercase tracking-wider text-emerald-400">
                Maintainers
              </div>
              <p className="mt-2 text-base font-semibold text-white">TraceOps AI</p>
              <p className="mt-1 text-sm text-zinc-400">
                TraceOps AI · Deterministic Runtime Circuit-Breaker · Apache 2.0
              </p>
            </div>

            <div>
              <div className="font-mono text-xs uppercase tracking-wider text-emerald-400">
                Privacy &amp; Zero-PII Egress
              </div>
              <p className="mt-2 text-sm leading-relaxed text-zinc-400">
                All Tier 1 and Tier 2 evaluations run locally in-process. Pre-export PII redaction
                scrubs attributes, span names, and payloads before any OTLP telemetry leaves the
                host.
              </p>
            </div>

            <div>
              <div className="font-mono text-xs uppercase tracking-wider text-emerald-400">
                Contact &amp; License
              </div>
              <p className="mt-2 text-sm text-zinc-300">
                Direct:{" "}
                <a
                  href="mailto:security@traceopsai.tech"
                  className="font-mono text-emerald-400 underline decoration-emerald-500/40 underline-offset-4 hover:text-emerald-300"
                >
                  security@traceopsai.tech
                </a>
              </p>
              <p className="mt-2 text-xs text-zinc-400">
                Licensed under the Apache License, Version 2.0 ·{" "}
                <a href="/privacy/" className="underline hover:text-zinc-200">
                  Privacy
                </a>{" "}
                ·{" "}
                <a href="/terms/" className="underline hover:text-zinc-200">
                  Terms
                </a>
              </p>
              <p className="mt-1 font-mono text-xs text-zinc-500">
                Canonical: https://www.traceopsai.tech
              </p>
            </div>
          </div>
        </div>
      </footer>
    </div>
  );
}
