import Link from "next/link";

export default function PrivacyPage() {
  return (
    <main className="mx-auto max-w-3xl px-6 py-16 text-zinc-200">
      <h1 className="text-3xl font-bold text-white">Privacy Policy</h1>
      <p className="mt-2 font-mono text-xs text-zinc-400">Effective: December 2026 · TraceOps AI</p>
      <section className="mt-8 space-y-4 text-sm leading-relaxed text-zinc-300">
        <p>
          TraceOps AI enforces deterministic Tier-1 PII and secret redaction in-process prior to
          OpenTelemetry span export, logging, or API responses.
        </p>
        <p>
          We do not sell personal data or train foundation models on customer agent payloads. For
          privacy or security inquiries, contact{" "}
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
