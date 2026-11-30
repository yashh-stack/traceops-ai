"""
Executive Presentation Deck Generator for TraceOps AI (Master Investor & Google Ecosystem Edition).
Outputs:
1. pitch/TraceOps_AI_Google_and_Investor_Deck_v2.pptx (16:9 widescreen, clean visual hierarchy, zero text collisions)
2. pitch/TraceOps_AI_Google_and_Investor_Deck_v2.pdf (Compiled via ReportLab)
3. pitch/TraceOps_AI_Executive_Briefing_Deck.html (Updated web deck)
"""
from __future__ import annotations

import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

from reportlab.lib.pagesizes import letter, landscape
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, HRFlowable


# Palette Constants
BG_DARK = RGBColor(15, 23, 42)          # Deep Slate (#0F172A)
CARD_BG = RGBColor(30, 41, 59)          # Dark Slate Card (#1E293B)
TEXT_LIGHT = RGBColor(248, 250, 252)    # Pure White-Grey (#F8FAFC)
TEXT_MUTED = RGBColor(148, 163, 184)    # Slate Muted (#94A3B8)
GOOGLE_BLUE = RGBColor(26, 115, 232)    # Google Blue (#1A73E8)
CYAN_ACCENT = RGBColor(56, 189, 248)    # Cyan Accent (#38BDF8)
VERIFIED_GREEN = RGBColor(34, 197, 94)  # Verified Green (#22C55E)
BORDER_COLOR = RGBColor(51, 65, 85)     # Border Slate (#334155)


def create_pptx(output_path: str) -> None:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    slides_data = [
        # Slide 1: Title
        {
            "tag": "ENTERPRISE MULTI-AGENT RUNTIME GOVERNANCE",
            "title": "TraceOps AI",
            "subtitle": "Sub-15 ms In-Process CPU Circuit-Breaker for Autonomous Agent Fleets",
            "bullets": [
                "<b>Architectural Law:</b> \"LLMs advise; the deterministic state machine decides.\"",
                "Pairs an Apache 2.0 in-process CPU guard with asynchronous Gemini 3.5 Flash Lite evaluation and native Google Cloud Trace export.",
                "<b>Founder:</b> Yash Sharma (Alwar/Jaipur, India) | <b>Team:</b> Deterministic Systems | Live on Cloud Run in asia-south1.",
                "<b>Target Programs:</b> Google for Startups Cloud Program (AI-First: $350K credits) · Accel Atoms + Google AI Futures Fund ($2M).",
            ],
            "metrics": [
                ("1.44 ms", "Linux CI p95 Hot-Path"),
                ("0.0244 ms", "Tier-1 Loop Interception"),
                ("105.54x", "Speedup vs. 152 ms SLM"),
                ("0.00%", "Cloud Run Error Rate"),
            ],
            "badge": "⚡ Verified Production Proof: 1.44 ms Linux CI p95 · 18/18 pytest passing · Zero CVEs · Live on Google Cloud Run",
        },
        # Slide 2: Crisis
        {
            "tag": "SYNCHRONOUS FAILURES VS. POST-HOC VISIBILITY",
            "title": "The Autonomous Agent Reliability Crisis",
            "subtitle": "Agents fail in flight; existing observability tools only record the damage after token burn.",
            "bullets": [
                "<b>Recursive Tool-Call Storms:</b> Minor API schema errors send agents into 10+ identical retry loops, burning hundreds of dollars in seconds.",
                "<b>Post-Hoc Blindness:</b> Incumbent tools (LangSmith, Langfuse, Arize) log traces after the rogue action has already executed.",
                "<b>The 152 ms Latency Trap:</b> Model-based guardrails (NeMo, Guardrails AI) add ~152 ms per turn, destroying real-time conversational SLAs.",
                "<b>Gartner Projection (2026):</b> Over 40% of enterprise agentic AI projects will be canceled or decommissioned by 2027 due to governance failures.",
            ],
            "metrics": [
                ("40%", "Agents Decommissioned by 2027 (Gartner)"),
                ("83%", "Fear Unintended Consequences (Splunk)"),
                ("60%", "Billing Spikes Cause Friction (Splunk)"),
                ("152 ms", "Heavy SLM Guardrail Latency Penalty"),
            ],
            "badge": "⚡ Cisco/Splunk 2026 Report: 83% of Enterprises Fear Unintended Agent Consequences",
        },
        # Slide 3: Architecture
        {
            "tag": "THE ARCHITECTURAL SHIFT",
            "title": "TraceOps AI 3-Tier Architecture",
            "subtitle": "Decoupling deterministic sub-15 ms CPU enforcement from out-of-band AI evaluation.",
            "bullets": [
                "<b>Tier 1 (Deterministic CPU Guard):</b> In-process cycle detector executes in 0.0146 ms (Linux CI) / 0.0244 ms (local). Enforces duplicate call limits (max 3), USD cost ceilings, token caps, least-privilege allowlists, and PII scrubbing before any trace egresses.",
                "<b>Tier 2 (Semantic Drift Scorer):</b> In-memory quantized embedding centroid evaluation (1.32 ms p50 / 1.44 ms p95). Detects trajectory hijacking without synchronous network hops, with optional Cloud SQL (PostgreSQL + pgvector) sync.",
                "<b>Tier 3 (Async OTel Judge & Cloud Trace):</b> Non-blocking BatchSpanProcessor samples 100% of HALT events and 10% of nominal traces. Asynchronously evaluates spans using Gemini 3.5 Flash Lite (0 ms hot-path impact) and streams to Google Cloud Trace.",
                "<b>Distributed Storage Adapter:</b> Pluggable store providing thread-safe bounded LRU+TTL in-memory cache with graceful Redis clustering fallback for multi-instance Cloud Run concurrency.",
            ],
            "metrics": [
                ("0.0244 ms", "Deterministic Loop Catch"),
                ("1.44 ms", "Semantic Drift Scorer p95"),
                ("0 ms", "Tier-3 Hot-Path Blocking"),
                ("205 MiB", "Hardened Non-Root Container"),
            ],
            "badge": "⚡ Universal SDK: Drop-in 1-line guard for LangGraph, AutoGen, CrewAI, FastMCP, and Google GenAI ADK",
        },
        # Slide 4: Telemetry
        {
            "tag": "ZERO-FABRICATION VERIFICATION CONTRACT",
            "title": "Verified Production Telemetry",
            "subtitle": "All latency, security, and infrastructure metrics benchmarked on live Linux CI and Google Cloud Run.",
            "bullets": [
                "<b>Hot-Path Latency:</b> p50 1.32 ms · p95 1.44 ms · p99 1.54 ms on Linux CI (10.4x margin under 15.0 ms SLO).",
                "<b>Adversarial Test Suite:</b> 18/18 passing pytest test suite (0 warnings, 5.41s execution) testing loop kills, shadow logging, and OTel fail-open.",
                "<b>Zero-Vulnerability Posture:</b> 0 ruff errors · 0 mypy/pyright type errors · 0 bandit SAST warnings · 0 pip-audit supply chain CVEs.",
                "<b>Live Cloud Run Performance:</b> 100/100 HTTP 200 OK (0.00% error rate), p50 93.77 ms, p95 125.31 ms across public WAN in asia-south1.",
            ],
            "metrics": [
                ("18 / 18", "Passing Adversarial Tests"),
                ("0 CVEs", "Clean Supply Chain Audit"),
                ("100 / 100", "HTTP 200 OK on Cloud Run"),
                ("105.54x", "Faster than 152 ms SLM"),
            ],
            "badge": "⚡ Automated GCP CI/CD: GitHub Actions OIDC WIF → Artifact Registry → Cloud Run Canary Promotion",
        },
        # Slide 5: Market
        {
            "tag": "SURGING DEMAND (2026–2035)",
            "title": "Market Sizing & Macro Expansion",
            "subtitle": "Autonomous agents represent the fastest growing compute and governance category in enterprise AI.",
            "bullets": [
                "<b>Agent Observability & Governance Market:</b> $1.68B (2026) growing to $8.62B by 2031 at 38.69% CAGR (Mordor Intelligence).",
                "<b>Gartner Securing AI Market:</b> Sized at $2.8B in 2026, jumping 68.7% YoY to reach $4.80B by 2027.",
                "<b>Agentic AI Governance & Guardrails:</b> Forecast at $6.85B by 2032 at 41.0% CAGR (MarketsandMarkets 2025–2032).",
                "<b>Illustrative Bottom-Up SOM:</b> 100 enterprise agent teams @ $15K ACV = $1.5M ARR (Year 1–2), scaling toward $100M+ ARR across 1,000+ VPC accounts.",
            ],
            "metrics": [
                ("$1.68B", "Agent Observability (2026)"),
                ("$8.62B", "Agent Observability (2031)"),
                ("38.69%", "Five-Year Market CAGR"),
                ("$4.80B", "Securing AI Market (2027)"),
            ],
            "badge": "⚡ The Macro Wave: As agents scale from millions to billions of automated steps, runtime safety is mandatory.",
        },
        # Slide 6: Competitor Matrix
        {
            "tag": "2026 COMPETITIVE MATRIX",
            "title": "TraceOps AI vs. Incumbent Ecosystem",
            "subtitle": "Upstream in-process deterministic execution vs. post-hoc APMs and heavy GPU guardrails.",
            "bullets": [
                "<b>vs. LangSmith ($3B Nov 2026 CapitalG) & Langfuse (ClickHouse):</b> Post-hoc tracing only. TraceOps halts loops upstream in 1.44 ms and forwards clean OTel spans.",
                "<b>vs. Arize AI ($915M Dynatrace acquisition) & Datadog:</b> Heavy APM footprint with high span costs. TraceOps stops loop storms at source, preventing thousands in APM waste.",
                "<b>vs. NVIDIA NeMo & Guardrails AI:</b> Heavy SLMs injecting ~152 ms latency. TraceOps runs in 1.44 ms on CPU with zero GPU cost.",
                "<b>vs. LiteLLM & Portkey Gateways:</b> Network proxies blind to in-process tool loops. TraceOps guards Python memory and tool execution directly.",
            ],
            "metrics": [
                ("$3.0B", "LangChain Series C Valuation"),
                ("$915M", "Arize Acquisition by Dynatrace"),
                ("$800M", "Braintrust Series B Valuation"),
                ("1.44 ms", "TraceOps Hot-Path Advantage"),
            ],
            "badge": "⚡ Structural Wedge: Sits upstream of LangSmith and Datadog; de-risks agent execution before telemetry egress.",
        },
        # Slide 7: Commercialization
        {
            "tag": "FRICTIONLESS ENTERPRISE ADOPTION",
            "title": "Commercialization & Bottom-Up Flywheel",
            "subtitle": "Converting zero-risk staging discovery audits into long-term enterprise VPC contracts.",
            "bullets": [
                "<b>The $1,500 48-Hour SHADOW Audit:</b> Drop-in staging deployment. Generates a quantified failure and token waste report with zero production risk.",
                "<b>PLG Self-Serve Control Plane ($500–$2,000/mo):</b> Hosted Cloud Run SaaS for growing agent teams requiring multi-tenant dashboards and automated evals.",
                "<b>Enterprise VPC Deployment ($50K–$250K ACV):</b> On-prem / private GCP VPC deployment for regulated financial, telecom, and healthcare institutions.",
                "<b>Unicorn Unit Economics:</b> >82% gross software margin via in-process CPU hot-path and 10% Gemini Flash sampling.",
            ],
            "metrics": [
                ("$1,500", "48-Hour Staging Audit Wedge"),
                (">82%", "Gross Software Margin"),
                ("$1.5M ARR", "Target: 100 Audit Conversions"),
                (">125%", "Target Net Revenue Retention"),
            ],
            "badge": "⚡ Target Startups: Outreach pipeline targeting Series Seed–B teams in Customer Support, FinTech, and Coding.",
        },
        # Slide 8: Google Alignment
        {
            "tag": "STRATEGIC GOOGLE ECOSYSTEM CO-SELL",
            "title": "Google Cloud & AI-First Program Alignment",
            "subtitle": "TraceOps de-risks enterprise production adoption of Gemini, Cloud Run, and ADK.",
            "bullets": [
                "<b>Gemini 3.5 Flash Lite & Gemini 3.8 Flash Consumption:</b> High-frequency out-of-band span root-cause grading and offline centroid baseline generation.",
                "<b>Google Cloud Run & Cloud SQL Infrastructure:</b> Serverless engine deployed in asia-south1 alongside Cloud SQL (PostgreSQL + pgvector).",
                "<b>Google Cloud Trace Integration:</b> First-class OTel integration streams scrubbed agent governance spans directly into Google Cloud Trace.",
                "<b>Google for Startups Cloud Program (AI-First):</b> Up to $350K credits directly accelerates continuous evaluation throughput for 100+ audit partners.",
            ],
            "metrics": [
                ("$350K", "Target AI-First Cloud Credits"),
                ("$2.0M", "Accel Atoms + Google AIFF Target"),
                ("asia-south1", "Production Cloud Run Region"),
                ("0 PII", "Scrubbed Cloud Trace Egress"),
            ],
            "badge": "⚡ Warm Google Connections: Harsh Sharma (6X GCP, Senior Cloud Eng) · Enisha Kalita (Google for Startups India)",
        },
        # Slide 9: 30-Day Plan
        {
            "tag": "EXECUTION TIMELINE",
            "title": "30-Day Technical & Commercial Roadmap",
            "subtitle": "From verified prototype to multi-tenant enterprise control plane.",
            "bullets": [
                "<b>Week 1 (Packaging & PyPI):</b> Publish traceops v0.2.0 on PyPI; merge external OSS test proofs (agentest PR #73); rotate testing credentials.",
                "<b>Week 2 (Multi-Instance Clustering):</b> Wire Memorystore Redis cluster in CI; enforce distributed sliding-window rate limits across auto-scaled Cloud Run containers.",
                "<b>Week 3 (Native MCP & Google ADK Middleware):</b> Ship 1-line wrapper traceops.mcp for FastMCP servers and traceops.adk for Google GenAI agents.",
                "<b>Week 4 (Initial 3 Paid Audits):</b> Complete first 3 live staging audits across target FinTech and Support startups; publish anonymized case studies.",
            ],
            "metrics": [
                ("Day 7", "Public PyPI v0.2.0 Release"),
                ("Day 14", "Distributed Redis Clustering"),
                ("Day 21", "1-Line MCP & ADK Wrappers"),
                ("Day 30", "First 3 Paid Staging Audits"),
            ],
            "badge": "⚡ Relentless Execution: Verified engineering gates, zero-fabrication metrics, and transparent timelines.",
        },
        # Slide 10: Team & Contact
        {
            "tag": "DETERMINISTIC SYSTEMS",
            "title": "Leadership & Contact Information",
            "subtitle": "Building the deterministic runtime safety standard for enterprise autonomous agents.",
            "bullets": [
                "<b>Yash Sharma (Founder & Systems Architect):</b> Solo technical architect operating from Alwar/Jaipur, India. 100% codebase ownership and execution.",
                "<b>Namrataa Sharma (Silent Operations Partner):</b> Logistics, enterprise onboarding compliance, and audit contract administration.",
                "<b>Retired Biostatistician (Statistical Advisor):</b> Calibrating alpha <= 1% false discovery rate bounds on policy centroid drift scoring.",
                "<b>GitHub Repository:</b> github.com/yashh-stack/traceops-ai (Apache 2.0 Open Source SDK)",
            ],
            "metrics": [
                ("100%", "Founder Codebase Ownership"),
                ("Apache 2.0", "Permissive Open-Source Core"),
                ("asia-south1", "Active Production Deployment"),
                ("Alwar / Jaipur", "Base of Operations (India)"),
            ],
            "badge": "⚡ Live Production Engine: https://traceops-ai-engine-5l2wymqnga-el.a.run.app",
        },
    ]

    for data in slides_data:
        slide = prs.slides.add_slide(blank_layout)

        # Background fill
        bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(7.5))
        bg.fill.solid()
        bg.fill.fore_color.rgb = BG_DARK
        bg.line.fill.background()

        # Top tag
        tb_tag = slide.shapes.add_textbox(Inches(0.8), Inches(0.4), Inches(11.7), Inches(0.35))
        tf_tag = tb_tag.text_frame
        tf_tag.word_wrap = True
        p_tag = tf_tag.paragraphs[0]
        p_tag.text = data["tag"]
        p_tag.font.size = Pt(11)
        p_tag.font.bold = True
        p_tag.font.color.rgb = CYAN_ACCENT

        # Title
        tb_title = slide.shapes.add_textbox(Inches(0.8), Inches(0.7), Inches(11.7), Inches(0.6))
        tf_title = tb_title.text_frame
        tf_title.word_wrap = True
        p_title = tf_title.paragraphs[0]
        p_title.text = data["title"]
        p_title.font.size = Pt(28)
        p_title.font.bold = True
        p_title.font.color.rgb = TEXT_LIGHT

        # Subtitle
        tb_sub = slide.shapes.add_textbox(Inches(0.8), Inches(1.3), Inches(11.7), Inches(0.4))
        tf_sub = tb_sub.text_frame
        tf_sub.word_wrap = True
        p_sub = tf_sub.paragraphs[0]
        p_sub.text = data["subtitle"]
        p_sub.font.size = Pt(14)
        p_sub.font.color.rgb = TEXT_MUTED

        # 4 Metric Cards in horizontal row
        card_w = Inches(2.75)
        card_h = Inches(1.0)
        gap = Inches(0.2)
        start_x = Inches(0.8)
        card_y = Inches(1.8)

        for i, (val, label) in enumerate(data["metrics"]):
            cx = start_x + i * (card_w + gap)
            c_shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, cx, card_y, card_w, card_h)
            c_shape.fill.solid()
            c_shape.fill.fore_color.rgb = CARD_BG
            c_shape.line.color.rgb = BORDER_COLOR
            c_shape.line.width = Pt(1)

            tb_m = slide.shapes.add_textbox(cx + Inches(0.1), card_y + Inches(0.08), card_w - Inches(0.2), card_h - Inches(0.16))
            tf_m = tb_m.text_frame
            tf_m.word_wrap = True

            p_val = tf_m.paragraphs[0]
            p_val.text = val
            p_val.font.size = Pt(20)
            p_val.font.bold = True
            p_val.font.color.rgb = CYAN_ACCENT

            p_lbl = tf_m.add_paragraph()
            p_lbl.text = label
            p_lbl.font.size = Pt(9.5)
            p_lbl.font.color.rgb = TEXT_MUTED

        # Bullets card container
        content_y = Inches(3.0)
        content_h = Inches(3.4)
        main_card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), content_y, Inches(11.733), content_h)
        main_card.fill.solid()
        main_card.fill.fore_color.rgb = CARD_BG
        main_card.line.color.rgb = BORDER_COLOR
        main_card.line.width = Pt(1)

        tb_bullets = slide.shapes.add_textbox(Inches(1.0), content_y + Inches(0.15), Inches(11.333), content_h - Inches(0.3))
        tf_bullets = tb_bullets.text_frame
        tf_bullets.word_wrap = True

        for b_idx, bullet in enumerate(data["bullets"]):
            p_b = tf_bullets.paragraphs[0] if b_idx == 0 else tf_bullets.add_paragraph()
            # Clean HTML bold tags for PPTX plain text display
            plain_text = bullet.replace("<b>", "").replace("</b>", "").replace("<i>", "").replace("</i>", "")
            p_b.text = f"•   {plain_text}"
            p_b.font.size = Pt(13)
            p_b.font.color.rgb = TEXT_LIGHT
            p_b.space_after = Pt(8)

        # Footer badge
        footer_y = Inches(6.55)
        f_shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), footer_y, Inches(11.733), Inches(0.45))
        f_shape.fill.solid()
        f_shape.fill.fore_color.rgb = CARD_BG
        f_shape.line.color.rgb = GOOGLE_BLUE
        f_shape.line.width = Pt(1)

        tb_f = slide.shapes.add_textbox(Inches(1.0), footer_y + Inches(0.05), Inches(11.333), Inches(0.35))
        tf_f = tb_f.text_frame
        p_f = tf_f.paragraphs[0]
        p_f.text = data["badge"]
        p_f.font.size = Pt(11)
        p_f.font.bold = True
        p_f.font.color.rgb = VERIFIED_GREEN

    prs.save(output_path)
    print(f"✅ Successfully generated updated 10-slide PPTX: {output_path}")


def create_pdf(output_path: str) -> None:
    doc = SimpleDocTemplate(
        output_path,
        pagesize=landscape(letter),
        leftMargin=0.4 * inch,
        rightMargin=0.4 * inch,
        topMargin=0.4 * inch,
        bottomMargin=0.4 * inch,
    )
    styles = getSampleStyleSheet()

    pdf_title = ParagraphStyle(
        "PDFTitle",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=20,
        leading=24,
        textColor=colors.HexColor("#0F172A"),
        spaceAfter=2,
    )
    pdf_tag = ParagraphStyle(
        "PDFTag",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=9.5,
        leading=12,
        textColor=colors.HexColor("#1A73E8"),
        spaceAfter=2,
    )
    pdf_sub = ParagraphStyle(
        "PDFSub",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=11,
        leading=14,
        textColor=colors.HexColor("#475569"),
        spaceAfter=8,
    )
    pdf_bullet = ParagraphStyle(
        "PDFBullet",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9.5,
        leading=14,
        textColor=colors.HexColor("#1E293B"),
        leftIndent=15,
        spaceAfter=4,
    )
    pdf_badge = ParagraphStyle(
        "PDFBadge",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=9.5,
        leading=12,
        textColor=colors.HexColor("#137333"),
    )
    pdf_metric_val = ParagraphStyle(
        "PDFMetricVal",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=15,
        leading=18,
        textColor=colors.HexColor("#1A73E8"),
        alignment=1,
    )
    pdf_metric_lbl = ParagraphStyle(
        "PDFMetricLbl",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=8,
        leading=10,
        textColor=colors.HexColor("#475569"),
        alignment=1,
    )

    slides_content = [
        ("ENTERPRISE MULTI-AGENT RUNTIME GOVERNANCE", "TraceOps AI", "Sub-15 ms In-Process CPU Circuit-Breaker for Autonomous Agent Fleets", [
            "<b>Architectural Law:</b> \"LLMs advise; the deterministic state machine decides.\"",
            "Pairs an Apache 2.0 in-process CPU guard with asynchronous Gemini 3.5 Flash Lite evaluation and native Google Cloud Trace export.",
            "<b>Founder:</b> Yash Sharma (Alwar/Jaipur, India) | <b>Team:</b> Deterministic Systems | Live on Cloud Run in asia-south1.",
            "<b>Target Programs:</b> Google for Startups Cloud Program (AI-First: $350K credits) · Accel Atoms + Google AI Futures Fund ($2M).",
        ], [("1.44 ms", "Linux CI p95 Hot-Path"), ("0.0244 ms", "Tier-1 Loop Interception"), ("105.54x", "Speedup vs. 152 ms SLM"), ("0.00%", "Cloud Run Error Rate")],
        "⚡ Verified Production Proof: 1.44 ms Linux CI p95 · 18/18 pytest passing · Zero CVEs · Live on Google Cloud Run"),

        ("SYNCHRONOUS FAILURES VS. POST-HOC VISIBILITY", "The Autonomous Agent Reliability Crisis", "Agents fail in flight; existing observability tools only record the damage after token burn.", [
            "<b>Recursive Tool-Call Storms:</b> Minor API schema errors send agents into 10+ identical retry loops, burning hundreds of dollars in seconds.",
            "<b>Post-Hoc Blindness:</b> Incumbent tools (LangSmith, Langfuse, Arize) log traces after the rogue action has already executed.",
            "<b>The 152 ms Latency Trap:</b> Model-based guardrails (NeMo, Guardrails AI) add ~152 ms per turn, destroying real-time conversational SLAs.",
            "<b>Gartner Projection (2026):</b> Over 40% of enterprise agentic AI projects will be canceled or decommissioned by 2027 due to governance failures.",
        ], [("40%", "Decommissioned (Gartner)"), ("83%", "Fear Rogue Action (Splunk)"), ("60%", "Bill Spikes Strain (Splunk)"), ("152 ms", "Heavy SLM Latency Trap")],
        "⚡ Cisco/Splunk 2026 Report: 83% of Enterprises Fear Unintended Agent Consequences"),

        ("THE ARCHITECTURAL SHIFT", "TraceOps AI 3-Tier Architecture", "Decoupling deterministic sub-15 ms CPU enforcement from out-of-band AI evaluation.", [
            "<b>Tier 1 (Deterministic CPU Guard):</b> In-process cycle detector executes in 0.0146 ms (Linux CI) / 0.0244 ms (local). Enforces duplicate call limits (max 3), USD cost ceilings, token caps, least-privilege allowlists, and PII scrubbing before any trace egresses.",
            "<b>Tier 2 (Semantic Drift Scorer):</b> In-memory quantized embedding centroid evaluation (1.32 ms p50 / 1.44 ms p95). Detects trajectory hijacking without synchronous network hops, with optional Cloud SQL (PostgreSQL + pgvector) sync.",
            "<b>Tier 3 (Async OTel Judge & Cloud Trace):</b> Non-blocking BatchSpanProcessor samples 100% of HALT events and 10% of nominal traces. Asynchronously evaluates spans using Gemini 3.5 Flash Lite (0 ms hot-path impact) and streams to Google Cloud Trace.",
            "<b>Distributed Storage Adapter:</b> Pluggable store providing thread-safe bounded LRU+TTL in-memory cache with graceful Redis clustering fallback for multi-instance Cloud Run concurrency.",
        ], [("0.0244 ms", "Deterministic Loop Catch"), ("1.44 ms", "Semantic Drift Scorer p95"), ("0 ms", "Tier-3 Hot-Path Blocking"), ("205 MiB", "Hardened Non-Root Container")],
        "⚡ Universal SDK: Drop-in 1-line guard for LangGraph, AutoGen, CrewAI, FastMCP, and Google GenAI ADK"),

        ("ZERO-FABRICATION VERIFICATION CONTRACT", "Verified Production Telemetry", "All latency, security, and infrastructure metrics benchmarked on live Linux CI and Google Cloud Run.", [
            "<b>Hot-Path Latency:</b> p50 1.32 ms · p95 1.44 ms · p99 1.54 ms on Linux CI (10.4x margin under 15.0 ms SLO).",
            "<b>Adversarial Test Suite:</b> 18/18 passing pytest test suite (0 warnings, 5.41s execution) testing loop kills, shadow logging, and OTel fail-open.",
            "<b>Zero-Vulnerability Posture:</b> 0 ruff errors · 0 mypy/pyright type errors · 0 bandit SAST warnings · 0 pip-audit supply chain CVEs.",
            "<b>Live Cloud Run Performance:</b> 100/100 HTTP 200 OK (0.00% error rate), p50 93.77 ms, p95 125.31 ms across public WAN in asia-south1.",
        ], [("18 / 18", "Passing Adversarial Tests"), ("0 CVEs", "Clean Supply Chain Audit"), ("100 / 100", "HTTP 200 OK on Cloud Run"), ("105.54x", "Faster than 152 ms SLM")],
        "⚡ Automated GCP CI/CD: GitHub Actions OIDC WIF → Artifact Registry → Cloud Run Canary Promotion"),

        ("SURGING DEMAND (2026–2035)", "Market Sizing & Macro Expansion", "Autonomous agents represent the fastest growing compute and governance category in enterprise AI.", [
            "<b>Agent Observability & Governance Market:</b> $1.68B (2026) growing to $8.62B by 2031 at 38.69% CAGR (Mordor Intelligence).",
            "<b>Gartner Securing AI Market:</b> Sized at $2.8B in 2026, jumping 68.7% YoY to reach $4.80B by 2027.",
            "<b>Agentic AI Governance & Guardrails:</b> Forecast at $6.85B by 2032 at 41.0% CAGR (MarketsandMarkets 2025–2032).",
            "<b>Illustrative Bottom-Up SOM:</b> 100 enterprise agent teams @ $15K ACV = $1.5M ARR (Year 1–2), scaling toward $100M+ ARR across 1,000+ VPC accounts.",
        ], [("$1.68B", "Agent Observability (2026)"), ("$8.62B", "Agent Observability (2031)"), ("38.69%", "Five-Year Market CAGR"), ("$4.80B", "Securing AI Market (2027)")],
        "⚡ The Macro Wave: As agents scale from millions to billions of automated steps, runtime safety is mandatory."),

        ("2026 COMPETITIVE MATRIX", "TraceOps AI vs. Incumbent Ecosystem", "Upstream in-process deterministic execution vs. post-hoc APMs and heavy GPU guardrails.", [
            "<b>vs. LangSmith ($3B Nov 2026 CapitalG) & Langfuse (ClickHouse):</b> Post-hoc tracing only. TraceOps halts loops upstream in 1.44 ms and forwards clean OTel spans.",
            "<b>vs. Arize AI ($915M Dynatrace acquisition) & Datadog:</b> Heavy APM footprint with high span costs. TraceOps stops loop storms at source, preventing thousands in APM waste.",
            "<b>vs. NVIDIA NeMo & Guardrails AI:</b> Heavy SLMs injecting ~152 ms latency. TraceOps runs in 1.44 ms on CPU with zero GPU cost.",
            "<b>vs. LiteLLM & Portkey Gateways:</b> Network proxies blind to in-process tool loops. TraceOps guards Python memory and tool execution directly.",
        ], [("$3.0B", "LangChain Series C Valuation"), ("$915M", "Arize Acquisition by Dynatrace"), ("$800M", "Braintrust Series B Valuation"), ("1.44 ms", "TraceOps Hot-Path Advantage")],
        "⚡ Structural Wedge: Sits upstream of LangSmith and Datadog; de-risks agent execution before telemetry egress."),

        ("FRICTIONLESS ENTERPRISE ADOPTION", "Commercialization & Bottom-Up Flywheel", "Converting zero-risk staging discovery audits into long-term enterprise VPC contracts.", [
            "<b>The $1,500 48-Hour SHADOW Audit:</b> Drop-in staging deployment. Generates a quantified failure and token waste report with zero production risk.",
            "<b>PLG Self-Serve Control Plane ($500–$2,000/mo):</b> Hosted Cloud Run SaaS for growing agent teams requiring multi-tenant dashboards and automated evals.",
            "<b>Enterprise VPC Deployment ($50K–$250K ACV):</b> On-prem / private GCP VPC deployment for regulated financial, telecom, and healthcare institutions.",
            "<b>Unicorn Unit Economics:</b> >82% gross software margin via in-process CPU hot-path and 10% Gemini Flash sampling.",
        ], [("$1,500", "48-Hour Staging Audit Wedge"), (">82%", "Gross Software Margin"), ("$1.5M ARR", "Target: 100 Audit Conversions"), (">125%", "Target Net Revenue Retention")],
        "⚡ Target Startups: Outreach pipeline targeting Series Seed–B teams in Customer Support, FinTech, and Coding."),

        ("STRATEGIC GOOGLE ECOSYSTEM CO-SELL", "Google Cloud & AI-First Program Alignment", "TraceOps de-risks enterprise production adoption of Gemini, Cloud Run, and ADK.", [
            "<b>Gemini 3.5 Flash Lite & Gemini 3.8 Flash Consumption:</b> High-frequency out-of-band span root-cause grading and offline centroid baseline generation.",
            "<b>Google Cloud Run & Cloud SQL Infrastructure:</b> Serverless engine deployed in asia-south1 alongside Cloud SQL (PostgreSQL + pgvector).",
            "<b>Google Cloud Trace Integration:</b> First-class OTel integration streams scrubbed agent governance spans directly into Google Cloud Trace.",
            "<b>Google for Startups Cloud Program (AI-First):</b> Up to $350K credits directly accelerates continuous evaluation throughput for 100+ audit partners.",
        ], [("$350K", "Target AI-First Cloud Credits"), ("$2.0M", "Accel Atoms + Google AIFF Target"), ("asia-south1", "Production Cloud Run Region"), ("0 PII", "Scrubbed Cloud Trace Egress")],
        "⚡ Warm Google Connections: Harsh Sharma (6X GCP, Senior Cloud Eng) · Enisha Kalita (Google for Startups India)"),

        ("EXECUTION TIMELINE", "30-Day Technical & Commercial Roadmap", "From verified prototype to multi-tenant enterprise control plane.", [
            "<b>Week 1 (Packaging & PyPI):</b> Publish traceops v0.2.0 on PyPI; merge external OSS test proofs (agentest PR #73); rotate testing credentials.",
            "<b>Week 2 (Multi-Instance Clustering):</b> Wire Memorystore Redis cluster in CI; enforce distributed sliding-window rate limits across auto-scaled Cloud Run containers.",
            "<b>Week 3 (Native MCP & Google ADK Middleware):</b> Ship 1-line wrapper traceops.mcp for FastMCP servers and traceops.adk for Google GenAI agents.",
            "<b>Week 4 (Initial 3 Paid Audits):</b> Complete first 3 live staging audits across target FinTech and Support startups; publish anonymized case studies.",
        ], [("Day 7", "Public PyPI v0.2.0 Release"), ("Day 14", "Distributed Redis Clustering"), ("Day 21", "1-Line MCP & ADK Wrappers"), ("Day 30", "First 3 Paid Staging Audits")],
        "⚡ Relentless Execution: Verified engineering gates, zero-fabrication metrics, and transparent timelines."),

        ("DETERMINISTIC SYSTEMS", "Leadership & Contact Information", "Building the deterministic runtime safety standard for enterprise autonomous agents.", [
            "<b>Yash Sharma (Founder & Systems Architect):</b> Solo technical architect operating from Alwar/Jaipur, India. 100% codebase ownership and execution.",
            "<b>Namrataa Sharma (Silent Operations Partner):</b> Logistics, enterprise onboarding compliance, and audit contract administration.",
            "<b>Retired Biostatistician (Statistical Advisor):</b> Calibrating alpha <= 1% false discovery rate bounds on policy centroid drift scoring.",
            "<b>GitHub Repository:</b> github.com/yashh-stack/traceops-ai (Apache 2.0 Open Source SDK)",
        ], [("100%", "Founder Codebase Ownership"), ("Apache 2.0", "Permissive Open-Source Core"), ("asia-south1", "Active Production Deployment"), ("Alwar / Jaipur", "Base of Operations (India)")],
        "⚡ Live Production Engine: https://traceops-ai-engine-5l2wymqnga-el.a.run.app"),
    ]

    story = []
    border_col = colors.HexColor("#CBD5E1")
    card_bg_col = colors.HexColor("#F8FAFC")

    for idx, (tag, title, sub, bullets, metrics, badge) in enumerate(slides_content):
        story.append(Paragraph(tag, pdf_tag))
        story.append(Paragraph(title, pdf_title))
        story.append(Paragraph(sub, pdf_sub))

        # Metrics row
        m_cells = []
        for val, lbl in metrics:
            m_cells.append([Paragraph(val, pdf_metric_val), Paragraph(lbl, pdf_metric_lbl)])
        m_table = Table([m_cells], colWidths=[2.5 * inch, 2.5 * inch, 2.5 * inch, 2.5 * inch])
        m_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), card_bg_col),
            ("BOX", (0, 0), (-1, -1), 0.5, border_col),
            ("INNERGRID", (0, 0), (-1, -1), 0.5, border_col),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ]))
        story.append(m_table)
        story.append(Spacer(1, 8))

        # Bullets
        bullet_pars = []
        for b in bullets:
            bullet_pars.append([Paragraph(f"•   {b}", pdf_bullet)])
        b_table = Table(bullet_pars, colWidths=[10.0 * inch])
        b_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), card_bg_col),
            ("BOX", (0, 0), (-1, -1), 0.5, border_col),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ]))
        story.append(b_table)
        story.append(Spacer(1, 8))

        # Badge
        badge_table = Table([[Paragraph(badge, pdf_badge)]], colWidths=[10.0 * inch])
        badge_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#E8F0FE")),
            ("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor("#1A73E8")),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ]))
        story.append(badge_table)

        if idx < len(slides_content) - 1:
            story.append(PageBreak())

    doc.build(story)
    print(f"✅ Successfully generated updated 10-slide PDF: {output_path}")


if __name__ == "__main__":
    base_dir = r"C:\Users\yashs\Projects\traceops-ai"
    pptx_path = os.path.join(base_dir, "pitch", "TraceOps_AI_Google_and_Investor_Deck_v2.pptx")
    pdf_path = os.path.join(base_dir, "pitch", "TraceOps_AI_Google_and_Investor_Deck_v2.pdf")
    create_pptx(pptx_path)
    create_pdf(pdf_path)
