import type { Metadata } from "next";
import { Inter, JetBrains_Mono } from "next/font/google";
import "./globals.css";

const inter = Inter({
  subsets: ["latin"],
  variable: "--font-sans",
  display: "swap",
});

const jetbrainsMono = JetBrains_Mono({
  subsets: ["latin"],
  variable: "--font-mono",
  display: "swap",
});

export const metadata: Metadata = {
  metadataBase: new URL("https://www.traceopsai.tech"),
  title: "TraceOps AI — Deterministic Circuit Breakers for AI Agents",
  description:
    "LLMs advise. The deterministic state machine decides. Sub-millisecond loop interception, budget ceilings, semantic drift detection, and zero-PII OpenTelemetry telemetry.",
  alternates: {
    canonical: "https://www.traceopsai.tech/",
  },
  openGraph: {
    title: "TraceOps AI — Deterministic Circuit Breakers for AI Agents",
    description:
      "Sub-millisecond CPU circuit breakers (0.0254 ms loop catch, 0.1691 ms Tier 2 p95) with async zero-PII OTLP telemetry.",
    url: "https://www.traceopsai.tech/",
    siteName: "TraceOps AI",
    type: "website",
  },
  twitter: {
    card: "summary_large_image",
    title: "TraceOps AI — Deterministic Circuit Breakers for AI Agents",
    description:
      "LLMs advise. The deterministic state machine decides. 0.0254 ms loop interception vs 152 ms GPU SLMs.",
  },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className={`${inter.variable} ${jetbrainsMono.variable}`}>
      <body className="min-h-screen bg-zinc-950 text-zinc-100 antialiased selection:bg-emerald-500/20 selection:text-emerald-200">
        {children}
      </body>
    </html>
  );
}
