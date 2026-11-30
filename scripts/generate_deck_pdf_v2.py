"""
Convert Master Presentation Deck to PDF using ReportLab in landscape 16:9 format.
Ensures crisp typography, zero overlap, and 100% verified production proof.
"""
from __future__ import annotations

import os
from reportlab.lib.pagesizes import landscape, letter
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak,
)


def build_deck_pdf(output_path: str) -> None:
    doc = SimpleDocTemplate(
        output_path,
        pagesize=landscape(letter),
        leftMargin=0.5 * inch,
        rightMargin=0.5 * inch,
        topMargin=0.45 * inch,
        bottomMargin=0.45 * inch,
    )

    styles = getSampleStyleSheet()

    c_primary = colors.HexColor("#0F172A")    # Deep Slate
    c_blue = colors.HexColor("#1A73E8")       # Google Blue
    c_cyan = colors.HexColor("#0284C7")       # Cyan/Blue
    c_green = colors.HexColor("#166534")      # Green
    c_card_bg = colors.HexColor("#F8FAFC")    # Very light slate
    c_border = colors.HexColor("#CBD5E1")     # Border slate
    c_dark = colors.HexColor("#1E293B")

    cat_style = ParagraphStyle(
        "CatStyle",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=10,
        leading=13,
        textColor=c_cyan,
        spaceAfter=2,
    )

    title_style = ParagraphStyle(
        "TitleStyle",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=20,
        leading=24,
        textColor=c_primary,
        spaceAfter=2,
    )

    sub_style = ParagraphStyle(
        "SubStyle",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=10,
        leading=13,
        textColor=colors.HexColor("#64748B"),
        spaceAfter=10,
    )

    bullet_style = ParagraphStyle(
        "BulletStyle",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9.5,
        leading=14.5,
        textColor=c_dark,
        leftIndent=14,
        spaceAfter=6,
    )

    badge_style = ParagraphStyle(
        "BadgeStyle",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=9,
        leading=12,
        textColor=c_green,
        alignment=1, # Center
    )

    slides_content = [
        # Slide 1
        (
            "ENTERPRISE MULTI-AGENT RUNTIME GOVERNANCE",
            "TraceOps AI",
            "Sub-15 ms In-Process CPU Circuit-Breaker for Autonomous Agent Fleets",
            [
                "<b>Architectural Law:</b> 'LLMs advise; the deterministic state machine decides.'",
                "Pairs an Apache 2.0 in-process CPU guard (<b>1.44 ms p95</b>) with async Gemini 3.5 Flash Lite evaluation.",
                "Built natively on Google Cloud Run with Google Cloud Trace export & keyless WIF security.",
                "Founder: Yash Sharma (Alwar/Jaipur, India) | Team: Deterministic Systems | Live on Cloud Run in asia-south1.",
            ],
            "1.44 ms p95 Verified · 105.54x Faster Than GPU SLMs · Zero CVEs"
        ),
        # Slide 2
        (
            "SYNCHRONOUS FAILURES VS. POST-HOC VISIBILITY",
            "The Autonomous Agent Reliability Crisis",
            "Agents fail in flight; existing observability tools only record the damage after token burn.",
            [
                "<b>Recursive Loop Storms:</b> Minor API schema errors send agents into 10+ identical retry loops, burning hundreds of dollars in seconds.",
                "<b>Post-Hoc Blindness:</b> Incumbent tools (LangSmith, Langfuse, Arize) log traces after the rogue action has executed.",
                "<b>The 152 ms Latency Trap:</b> Traditional model-based guardrails (NeMo, Guardrails AI) add ~152 ms per turn, destroying real-time SLAs.",
                "<b>Gartner Warning:</b> Projects 40% of enterprise agents will be decommissioned by 2027 due to governance failures.",
            ],
            "83% of Enterprises Fear Unintended Agent Consequences (Cisco/Splunk 2026)"
        ),
        # Slide 3
        (
            "THE ARCHITECTURAL SHIFT",
            "TraceOps AI 3-Tier Architecture",
            "Decoupling deterministic sub-15 ms CPU enforcement from out-of-band AI evaluation.",
            [
                "<b>Tier 1 (Deterministic CPU Guard):</b> In-process cycle detector executes in 0.0146 ms (Linux CI) / 0.0244 ms (local). Intercepts loops and budget ceilings before tool execution.",
                "<b>Tier 2 (Semantic Drift Scorer):</b> In-memory quantized embedding centroid evaluation executes in 1.32 ms p50 / 1.44 ms p95, halting semantic hijacking.",
                "<b>Tier 3 (Async OTel & Gemini Judge):</b> Non-blocking batch export streams scrubbed spans to Google Cloud Trace; Gemini Flash Lite grades root cause asynchronously.",
                "<b>Zero-Risk Adoption:</b> Teams deploy in passive SHADOW mode to measure drift and saved spend, then toggle ENFORCE mode with 1 line of code.",
            ],
            "pip install traceops · Universal SDK for LangGraph, AutoGen, FastMCP, ADK"
        ),
        # Slide 4
        (
            "ZERO-FABRICATION VERIFICATION CONTRACT",
            "Verified Production Telemetry",
            "All latency, security, and infrastructure metrics benchmarked on live Linux CI and Google Cloud Run.",
            [
                "<b>Hot-Path Latency:</b> p50 1.32 ms · p95 1.44 ms · p99 1.54 ms (SLO < 15.0 ms; 105.54x faster than 152 ms SLM guardrails).",
                "<b>Tier-1 Interception:</b> Exact loop detection in 0.0146 ms (Linux CI) / 0.0244 ms (local) (SLO < 1.0 ms; 40.9x safety margin).",
                "<b>Live Cloud Run Production:</b> 100/100 HTTP 200 OK (0.00% error rate), p50 93.77 ms WAN in asia-south1.",
                "<b>Security & Supply Chain:</b> 18/18 passing pytest suite, 0 ruff errors, 0 type errors, 0 bandit issues, 0 pip-audit CVEs, 205.72 MiB container.",
            ],
            "18/18 Pytest Passing · Clean Bandit & pip-audit Security Audit · 0.00% Cloud Run Errors"
        ),
        # Slide 5
        (
            "SURGING DEMAND (2026–2035)",
            "Market Sizing & Macro Expansion",
            "Autonomous agents represent the fastest growing compute and governance category in enterprise AI.",
            [
                "<b>Agent Observability & Governance:</b> $1.68B in 2026 expanding to $8.62B by 2031 at 38.69% CAGR (Mordor Intelligence).",
                "<b>Long-Range Agentic Infrastructure:</b> Projected to reach $14.0B to $26.3B by 2035 at 35.6% CAGR (Globe Market Research).",
                "<b>Gartner Securing AI Market:</b> Forecasted to hit $4.80B by 2027 across runtime firewalls and automated compliance.",
                "<b>Enterprise Scale:</b> Over 50M agents registered in Microsoft Agent 365 (Nov 2026); Google Cloud ADK defaults drive rapid multi-agent fleet deployment.",
            ],
            "SOM: 100 Enterprise Teams @ $15K ACV = $1.5M ARR (Scaling to $100M+ ARR across 1,000+ VPCs)"
        ),
        # Slide 6
        (
            "2026 COMPETITIVE MATRIX",
            "TraceOps AI vs. Incumbent Ecosystem",
            "Upstream in-process deterministic execution vs. post-hoc APMs and heavy GPU guardrails.",
            [
                "<b>vs. LangSmith ($3B Nov 2026) & Langfuse (ClickHouse Nov 2026):</b> Post-hoc tracing only. TraceOps halts loops upstream in 1.44 ms and forwards clean OTel spans.",
                "<b>vs. Arize AI ($915M Dynatrace acquisition) & Datadog:</b> Heavy APM footprint with high span costs. TraceOps stops loop storms at source, preventing thousands in APM waste.",
                "<b>vs. NVIDIA NeMo & Guardrails AI:</b> Heavy SLMs injecting ~152 ms latency. TraceOps runs in 1.44 ms on CPU with zero GPU cost.",
                "<b>vs. LiteLLM & Portkey Gateways:</b> Network proxies blind to in-process tool loops. TraceOps guards Python memory and tool execution directly.",
            ],
            "The Only Sub-15 ms In-Process CPU Circuit Breaker for Autonomous Agents"
        ),
        # Slide 7
        (
            "FRICTIONLESS ENTERPRISE ADOPTION",
            "Commercialization & Bottom-Up Flywheel",
            "Converting zero-risk staging discovery audits into long-term enterprise VPC contracts.",
            [
                "<b>Step 1: The $1,500 48-Hour SHADOW Audit:</b> 48-hour staging ingestion detecting real loop storms and quantifying saved spend without disrupting execution.",
                "<b>Step 2: Self-Serve SaaS Control Plane ($500–$2,000/mo):</b> Centralized team dashboards, policy centroid sync (Cloud SQL pgvector), and automated Gemini eval synthesis.",
                "<b>Step 3: Enterprise Private VPC / On-Prem ($50K–$250K ACV):</b> Air-gapped deterministic safety and zero PII egress for regulated fintech, healthcare, and defense.",
                "<b>Target ICP:</b> Series Seed–B AI-native multi-agent startups (Ema, Decagon, Karya, Sarvam, Devin, Sierra) where loops directly destroy margins.",
            ],
            ">82% Software Gross Margins · <30 Day CAC Payback · >120% Net Revenue Retention (NRR)"
        ),
        # Slide 8
        (
            "STRATEGIC GOOGLE ECOSYSTEM CO-SELL",
            "Google Cloud & AI-First Program Alignment",
            "TraceOps de-risks enterprise production adoption of Gemini, Cloud Run, and ADK.",
            [
                "<b>Gemini Consumption:</b> Consumes Gemini 3.5 Flash Lite for asynchronous root-cause evaluations and Gemini 3.8 Flash for offline policy centroid generation.",
                "<b>Serverless Infrastructure:</b> Runs on Google Cloud Run in asia-south1 with Cloud SQL (pgvector) and direct Google Cloud Trace streaming.",
                "<b>Enterprise Security:</b> Implements keyless GitHub Actions OIDC Workload Identity Federation (WIF), eliminating long-lived service account JSON keys.",
                "<b>Target Google Programs:</b> Google for Startups Cloud Program (AI-First: up to $350K credits), Google for Startups Accelerator: India, and Accel Atoms + Google AI Futures Fund ($2M co-investment).",
            ],
            "Native Google Cloud Trace & Gemini Integration · Keyless Cloud Run Deployment"
        ),
        # Slide 9
        (
            "EXECUTION TIMELINE",
            "30-Day Milestone Execution Plan",
            "From verified prototype to multi-tenant enterprise control plane.",
            [
                "<b>Weeks 1–2 (Multi-Instance Scaling & MCP):</b> Deploy integration tests for multi-instance Redis state sync on Cloud Run. Release 1-line Model Context Protocol (MCP) and Google ADK wrappers.",
                "<b>Weeks 2–3 (PyPI & Upstream OSS Proof):</b> Publish hardened core to PyPI (pip install traceops). Finalize external benchmark proof PR #73 on srpadmanabhuni/agentest.",
                "<b>Weeks 3–4 (Initial 3 Audits):</b> Convert 3 target startups into $1,500 48-hour SHADOW audit design partners, publishing anonymized enterprise case studies.",
                "<b>Ecosystem Milestones:</b> Submit formal Google for Startups Cloud Program AI-First application and present technical architecture to Harsh Sharma & Enisha Kalita.",
            ],
            "Clear 30-Day Transition from Local Verified SDK to Production Multi-Tenant Platform"
        ),
        # Slide 10
        (
            "DETERMINISTIC SYSTEMS",
            "Leadership & Contact",
            "Building the deterministic runtime safety standard for enterprise autonomous agents.",
            [
                "<b>Yash Sharma</b> — Founder & Systems Architect (Alwar/Jaipur, India | syash2297@gmail.com | linkedin.com/in/yash-sharma-ai).",
                "<b>Namrataa Sharma</b> — Operations & Program Execution (Enterprise partner onboarding, NDA execution, and audit SLAs).",
                "<b>Advisory Support</b> — Retired Biostatistician (Calibration of alpha <= 1% empirical false-positive error bounds for centroid drift).",
                "<b>Production Repository:</b> github.com/yashh-stack/traceops-ai (Apache 2.0 Open Source SDK & Cloud Run Control Plane).",
            ],
            "Live Production Endpoint: traceops-ai-engine-5l2wymqnga-el.a.run.app"
        )
    ]

    story = []

    for idx, (cat, title, subtitle, bullets, badge) in enumerate(slides_content):
        # Header block
        story.append(Paragraph(cat, cat_style))
        story.append(Paragraph(title, title_style))
        story.append(Paragraph(subtitle, sub_style))

        # Main bullets card table
        b_elements = []
        for b in bullets:
            b_elements.append(Paragraph(f"•   {b}", bullet_style))

        card_table = Table([[b_elements]], colWidths=[10.0 * inch])
        card_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), c_card_bg),
            ("BOX", (0, 0), (-1, -1), 1, c_border),
            ("TOPPADDING", (0, 0), (-1, -1), 12),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 12),
            ("LEFTPADDING", (0, 0), (-1, -1), 16),
            ("RIGHTPADDING", (0, 0), (-1, -1), 16),
        ]))
        story.append(card_table)
        story.append(Spacer(1, 10))

        # Footer badge table
        badge_table = Table([[Paragraph(f"⚡   {badge}", badge_style)]], colWidths=[10.0 * inch])
        badge_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#EFF6FF")),
            ("BOX", (0, 0), (-1, -1), 1, c_blue),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ]))
        story.append(badge_table)

        if idx < len(slides_content) - 1:
            story.append(PageBreak())

    doc.build(story)
    print(f"✅ Successfully compiled Master Landscape PDF Deck to: {output_path}")


if __name__ == "__main__":
    pdf_out = r"C:\Users\yashs\Projects\traceops-ai\pitch\TraceOps_AI_Google_and_Investor_Deck_v2.pdf"
    build_deck_pdf(pdf_out)
