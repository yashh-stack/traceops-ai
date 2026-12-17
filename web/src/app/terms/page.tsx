import Link from "next/link";

export default function TermsPage() {
  return (
    <main className="mx-auto max-w-3xl px-6 py-16 text-zinc-200">
      <h1 className="text-3xl font-bold text-white">Terms of Service</h1>
      <p className="mt-2 font-mono text-xs text-zinc-400">Effective: December 2026 · TraceOps AI</p>
      <section className="mt-8 space-y-4 text-sm leading-relaxed text-zinc-300">
        <p>
          The TraceOps AI core SDK is licensed under the Apache License, Version 2.0. Hosted
          control-plane endpoints are provided for runtime circuit-breaking and evaluation telemetry.
        </p>
        <p>
          Users are responsible for configuring policy thresholds and reviewing SHADOW-mode audit
          logs before enabling ENFORCE mode in production. Contact:{" "}
          <a href="mailto:security@traceopsai.tech" className="text-emerald-400 underline">
            security@traceopsai.tech
          </a>
          .
        </p>
      </section>
      <div className="mt-10">
        <Link href="/" className="font-mono text-xs text-emerald-400 underline">
          &larr; Back to TraceOps AI
        </Link>
      </div>
    </main>
  );
}
