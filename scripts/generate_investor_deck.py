"""
High-Fidelity Investor & Google Ecosystem Presentation Deck Generator for TraceOps AI.
Generates:
1. pitch/TraceOps_AI_Google_and_Investor_Deck_v2.pptx (10 widescreen slides, custom color scheme, exact metrics)
2. pitch/TraceOps_AI_Google_and_Investor_Deck_v2.pdf (via ReportLab matching exact slides)
Incorporates late 2026 data: LangSmith $3B, Dynatrace/Arize $915M, Langfuse AI Gateway, 1.44 ms vs 152 ms.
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
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak,
    HRFlowable,
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle


# ==============================================================================
# PART 1: POWERPOINT PRESENTATION BUILDER (.pptx)
# ==============================================================================

def create_pptx_deck(output_pptx_path: str) -> None:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    # Color Palette
    c_bg_dark = RGBColor(15, 23, 42)       # Slate 900
    c_card_dark = RGBColor(30, 41, 59)     # Slate 800
    c_blue_primary = RGBColor(26, 115, 232) # Google Blue
    c_cyan_accent = RGBColor(0, 229, 255)   # Cyan Accent
    c_green_accent = RGBColor(16, 185, 129) # Verified Green
    c_text_white = RGBColor(255, 255, 255)
    c_text_muted = RGBColor(148, 163, 184) # Slate 400
    c_border = RGBColor(51, 65, 85)

    def add_header(slide, category: str, title: str, subtitle: str) -> None:
        # Category Tracker
        cat_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.5), Inches(11.7), Inches(0.4))
        tf_c = cat_box.text_frame
        tf_c.word_wrap = True
        p_c = tf_c.paragraphs[0]
        p_c.text = category.upper()
        p_c.font.size = Pt(11)
        p_c.font.bold = True
        p_c.font.color.rgb = c_cyan_accent

        # Title
        title_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.85), Inches(11.7), Inches(0.8))
        tf_t = title_box.text_frame
        tf_t.word_wrap = True
        p_t = tf_t.paragraphs[0]
        p_t.text = title
        p_t.font.size = Pt(24)
        p_t.font.bold = True
        p_t.font.color.rgb = c_text_white

        # Subtitle
        sub_box = slide.shapes.add_textbox(Inches(0.8), Inches(1.55), Inches(11.7), Inches(0.5))
        tf_s = sub_box.text_frame
        tf_s.word_wrap = True
        p_s = tf_s.paragraphs[0]
        p_s.text = subtitle
        p_s.font.size = Pt(12)
        p_s.font.color.rgb = c_text_muted

    def add_metric_card(slide, left: float, top: float, width: float, height: float, val: str, label: str, color=c_cyan_accent) -> None:
        shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
        shape.fill.solid()
        shape.fill.fore_color.rgb = c_card_dark
        shape.line.color.rgb = c_border
        shape.line.width = Pt(1)

        tf = shape.text_frame
        tf.word_wrap = True
        tf.margin_top = Inches(0.15)
        tf.margin_bottom = Inches(0.1)

        p1 = tf.paragraphs[0]
        p1.text = val
        p1.alignment = PP_ALIGN.CENTER
        p1.font.size = Pt(26)
        p1.font.bold = True
        p1.font.color.rgb = color

        p2 = tf.add_paragraph()
        p2.text = label
        p2.alignment = PP_ALIGN.CENTER
        p2.font.size = Pt(10)
        p2.font.color.rgb = c_text_muted

    def add_bullet_card(slide, left: float, top: float, width: float, height: float, points: list[str]) -> None:
        shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
        shape.fill.solid()
        shape.fill.fore_color.rgb = c_card_dark
        shape.line.color.rgb = c_border
        shape.line.width = Pt(1)

        tf = shape.text_frame
        tf.word_wrap = True
        tf.margin_left = Inches(0.3)
        tf.margin_right = Inches(0.3)
        tf.margin_top = Inches(0.25)

        for i, pt_text in enumerate(points):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.text = f"•   {pt_text}"
            p.font.size = Pt(12)
            p.font.color.rgb = c_text_white
            p.space_after = Pt(12)

    def add_footer_badge(slide, text: str) -> None:
        box = slide.shapes.add_textbox(Inches(0.8), Inches(6.8), Inches(11.7), Inches(0.4))
        tf = box.text_frame
        p = tf.paragraphs[0]
        p.text = f"⚡ {text}"
        p.font.size = Pt(10)
        p.font.bold = True
        p.font.color.rgb = c_cyan_accent

    # ==================== SLIDE 1: TITLE & EXECUTIVE SUMMARY ====================
    s1 = prs.slides.add_slide(blank_layout)
    bg1 = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
    bg1.fill.solid()
    bg1.fill.fore_color.rgb = c_bg_dark
    bg1.line.fill.background()

    add_header(s1, "Enterprise Multi-Agent Runtime Governance", "TraceOps AI", "Sub-15 ms In-Process CPU Circuit-Breaker for Autonomous Agent Fleets")
    add_metric_card(s1, 0.8, 2.2, 2.7, 1.3, "1.44 ms", "Linux CI p95 Hot-Path", c_cyan_accent)
    add_metric_card(s1, 3.8, 2.2, 2.7, 1.3, "0.0244 ms", "Tier-1 Loop Interception", c_green_accent)
    add_metric_card(s1, 6.8, 2.2, 2.7, 1.3, "105.54x", "Speedup vs. 152 ms SLM", c_cyan_accent)
    add_metric_card(s1, 9.8, 2.2, 2.7, 1.3, "0.00%", "Cloud Run Error Rate (100/100)", c_green_accent)

    add_bullet_card(s1, 0.8, 3.8, 11.7, 2.8, [
        'Architectural Law: "LLMs advise; the deterministic state machine decides."',
        "Pairs an Apache 2.0 in-process CPU guard with asynchronous Gemini 3.5 Flash Lite evaluation and native Google Cloud Trace export.",
        "Founder: Yash Sharma (Alwar/Jaipur, India) | Team: Deterministic Systems | Live on Cloud Run in asia-south1.",
        "Target Programs: Google for Startups Cloud Program (AI-First: $350K credits) · Accel Atoms + Google AI Futures Fund ($2M).",
    ])
    add_footer_badge(s1, "Verified Production Proof: 1.44 ms Linux CI p95 · 18/18 pytest passing · Zero CVEs · Live on Google Cloud Run")

    # ==================== SLIDE 2: THE PROBLEM ====================
    s2 = prs.slides.add_slide(blank_layout)
    bg2 = s2.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
    bg2.fill.solid()
    bg2.fill.fore_color.rgb = c_bg_dark
    bg2.line.fill.background()

    add_header(s2, "Synchronous Failures vs. Post-Hoc Visibility", "The Autonomous Agent Reliability Crisis", "Agents fail in flight; existing observability tools only record the damage after token burn.")
    add_metric_card(s2, 0.8, 2.2, 2.7, 1.3, "40%", "Agents Decommissioned by 2027 (Gartner)", RGBColor(239, 68, 68))
    add_metric_card(s2, 3.8, 2.2, 2.7, 1.3, "83%", "Fear Unintended Consequences (Splunk)", RGBColor(245, 158, 11))
    add_metric_card(s2, 6.8, 2.2, 2.7, 1.3, "60%", "Billing Spikes Cause Friction (Splunk)", RGBColor(245, 158, 11))
    add_metric_card(s2, 9.8, 2.2, 2.7, 1.3, "152 ms", "Heavy SLM Guardrail Latency Penalty", RGBColor(239, 68, 68))

    add_bullet_card(s2, 0.8, 3.8, 11.7, 2.8, [
        "Recursive Tool-Call Storms: Minor API schema errors send agents into 10+ identical retry loops, burning hundreds of dollars in seconds.",
        "Post-Hoc Blindness: Incumbent tools (LangSmith, Langfuse, Arize) log traces after the rogue action has already executed.",
        "The 152 ms Latency Trap: Model-based guardrails (NeMo, Guardrails AI) add ~152 ms per turn, destroying real-time conversational SLAs.",
        "Gartner Projection (2026): Over 40% of enterprise agentic AI projects will be canceled or decommissioned by 2027 due to governance failures.",
    ])
    add_footer_badge(s2, "Cisco/Splunk 2026 Report: 83% of Enterprises Fear Unintended Agent Consequences")

    # ==================== SLIDE 3: 3-TIER ARCHITECTURE ====================
    s3 = prs.slides.add_slide(blank_layout)
    bg3 = s3.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
    bg3.fill.solid()
    bg3.fill.fore_color.rgb = c_bg_dark
    bg3.line.fill.background()

    add_header(s3, "The Architectural Shift", "TraceOps AI 3-Tier Architecture", "Decoupling deterministic sub-15 ms CPU enforcement from out-of-band AI evaluation.")
    add_metric_card(s3, 0.8, 2.2, 2.7, 1.3, "0.0244 ms", "Deterministic Loop Catch", c_green_accent)
    add_metric_card(s3, 3.8, 2.2, 2.7, 1.3, "1.44 ms", "Semantic Drift Scorer p95", c_cyan_accent)
    add_metric_card(s3, 6.8, 2.2, 2.7, 1.3, "0 ms", "Tier-3 Hot-Path Blocking", c_green_accent)
    add_metric_card(s3, 9.8, 2.2, 2.7, 1.3, "205 MiB", "Hardened Non-Root Container", c_cyan_accent)

    add_bullet_card(s3, 0.8, 3.8, 11.7, 2.8, [
        "Tier 1 (Deterministic CPU Guard): In-process cycle detector executes in 0.0146 ms (Linux CI) / 0.0244 ms (local). Enforces duplicate call limits (max 3), USD cost ceilings, token caps, least-privilege allowlists, and PII scrubbing before any trace egresses.",
        "Tier 2 (Semantic Drift Scorer): In-memory quantized embedding centroid evaluation (1.32 ms p50 / 1.44 ms p95). Detects trajectory hijacking without synchronous network hops, with optional Cloud SQL (PostgreSQL + pgvector) sync.",
        "Tier 3 (Async OTel Judge & Cloud Trace): Non-blocking BatchSpanProcessor samples 100% of HALT events and 10% of nominal traces. Asynchronously evaluates spans using Gemini 3.5 Flash Lite (0 ms hot-path impact) and streams to Google Cloud Trace.",
        "Distributed Storage Adapter: Pluggable store providing thread-safe bounded LRU+TTL in-memory cache with graceful Redis clustering fallback for multi-instance Cloud Run concurrency.",
    ])
    add_footer_badge(s3, "Universal SDK: Drop-in 1-line guard for LangGraph, AutoGen, CrewAI, FastMCP, and Google GenAI ADK")

    # ==================== SLIDE 4: VERIFIED TELEMETRY ====================
    s4 = prs.slides.add_slide(blank_layout)
    bg4 = s4.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
    bg4.fill.solid()
    bg4.fill.fore_color.rgb = c_bg_dark
    bg4.line.fill.background()

    add_header(s4, "Zero-Fabrication Verification Contract", "Verified Production Telemetry", "All latency, security, and infrastructure metrics benchmarked on live Linux CI and Google Cloud Run.")
    add_metric_card(s4, 0.8, 2.2, 2.7, 1.3, "18 / 18", "Passing Adversarial Tests", c_green_accent)
    add_metric_card(s4, 3.8, 2.2, 2.7, 1.3, "0 CVEs", "Clean Supply Chain Audit", c_green_accent)
    add_metric_card(s4, 6.8, 2.2, 2.7, 1.3, "100 / 100", "HTTP 200 OK on Cloud Run", c_cyan_accent)
    add_metric_card(s4, 9.8, 2.2, 2.7, 1.3, "105.54x", "Faster than 152 ms SLM", c_green_accent)

    add_bullet_card(s4, 0.8, 3.8, 11.7, 2.8, [
        "Hot-Path Latency: p50 1.32 ms · p95 1.44 ms · p99 1.54 ms on Linux CI (10.4x margin under 15.0 ms SLO).",
        "Adversarial Test Suite: 18/18 passing pytest test suite (0 warnings, 5.41s execution) testing loop kills, shadow logging, and OTel fail-open.",
        "Zero-Vulnerability Posture: 0 ruff errors · 0 mypy/pyright type errors · 0 bandit SAST warnings · 0 pip-audit supply chain CVEs.",
        "Live Cloud Run Performance: 100/100 HTTP 200 OK (0.00% error rate), p50 93.77 ms, p95 125.31 ms across public WAN in asia-south1.",
    ])
    add_footer_badge(s4, "Automated GCP CI/CD: GitHub Actions OIDC WIF → Artifact Registry → Cloud Run Canary Promotion")

    # ==================== SLIDE 5: MARKET OPPORTUNITY ====================
    s5 = prs.slides.add_slide(blank_layout)
    bg5 = s5.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
    bg5.fill.solid()
    bg5.fill.fore_color.rgb = c_bg_dark
    bg5.line.fill.background()

    add_header(s5, "Surging Demand (2026–2035)", "Market Sizing & Macro Expansion", "Autonomous agents represent the fastest growing compute and governance category in enterprise AI.")
    add_metric_card(s5, 0.8, 2.2, 2.7, 1.3, "$1.68B", "Agent Observability (2026)", c_cyan_accent)
    add_metric_card(s5, 3.8, 2.2, 2.7, 1.3, "$8.62B", "Agent Observability (2031)", c_green_accent)
    add_metric_card(s5, 6.8, 2.2, 2.7, 1.3, "$26.3B", "Agentic Observability by 2035", c_cyan_accent)
    add_metric_card(s5, 9.8, 2.2, 2.7, 1.3, "$4.80B", "Securing AI Market (2027)", c_green_accent)

    add_bullet_card(s5, 0.8, 3.8, 11.7, 2.8, [
        "Agent Observability & Governance Market: $1.68B (2026) growing to $8.62B by 2031 at 38.69% CAGR (Mordor Intelligence).",
        "Long-Term Expansion: Projected to surge to $26.3B by 2035 at a 35.8% CAGR (Globe Market Research, 2026).",
        "Enterprise Security Expansion: Gartner forecasts the Securing AI market to reach $4.80B by 2027.",
        "Bottom-Up Serviceable Obtainable Market (SOM): 100 enterprise agent teams @ $15K ACV = $1.5M ARR (Year 1–2), scaling toward $100M+ ARR across 1,000+ enterprise VPC accounts.",
    ])
    add_footer_badge(s5, "Macro Tailwind: 50M+ Enterprise Agents Active in 2026 (Microsoft Agent 365 / Google Cloud ADK)")

    # ==================== SLIDE 6: COMPETITIVE MATRIX ====================
    s6 = prs.slides.add_slide(blank_layout)
    bg6 = s6.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
    bg6.fill.solid()
    bg6.fill.fore_color.rgb = c_bg_dark
    bg6.line.fill.background()

    add_header(s6, "2026 Competitive Landscape", "TraceOps AI vs. Incumbent Ecosystem", "Upstream in-process deterministic execution vs. post-hoc observability and slow SLMs.")
    add_metric_card(s6, 0.8, 2.2, 2.7, 1.3, "$3.0B", "LangSmith (CapitalG Nov 2026)", c_cyan_accent)
    add_metric_card(s6, 3.8, 2.2, 2.7, 1.3, "$915M", "Arize Acquired by Dynatrace", c_cyan_accent)
    add_metric_card(s6, 6.8, 2.2, 2.7, 1.3, "1.44 ms", "TraceOps CPU Execution", c_green_accent)
    add_metric_card(s6, 9.8, 2.2, 2.7, 1.3, "152 ms", "NeMo / Guardrails SLM Hop", RGBColor(239, 68, 68))

    add_bullet_card(s6, 0.8, 3.8, 11.7, 2.8, [
        "vs. LangSmith ($3B Series C, Nov 2026) & Langfuse (ClickHouse AI Gateway): Post-hoc tracing only. TraceOps halts loops upstream in 1.44 ms and forwards clean, scrubbed OTel spans.",
        "vs. Arize AI ($915M Dynatrace acquisition, Aug 2026) & Datadog: Heavy APM footprint with high span costs. TraceOps stops loop storms at source, preventing thousands in APM waste.",
        "vs. NVIDIA NeMo & Guardrails AI: Heavy SLMs injecting ~152 ms latency. TraceOps runs in 1.44 ms on CPU with zero GPU cost.",
        "vs. LiteLLM & Portkey Gateways: Network proxies blind to in-process tool loops. TraceOps guards Python memory and tool execution directly.",
    ])
    add_footer_badge(s6, "Structural Wedge: Sits upstream of LangSmith and Datadog; de-risks agent execution before telemetry egress.")

    # ==================== SLIDE 7: COMMERCIALIZATION FLYWHEEL ====================
    s7 = prs.slides.add_slide(blank_layout)
    bg7 = s7.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
    bg7.fill.solid()
    bg7.fill.fore_color.rgb = c_bg_dark
    bg7.line.fill.background()

    add_header(s7, "Frictionless Enterprise Adoption", "Commercialization & Bottom-Up Flywheel", "Converting zero-risk staging discovery audits into long-term enterprise VPC contracts.")
    add_metric_card(s7, 0.8, 2.2, 2.7, 1.3, "$1,500", "48-Hour Staging Audit Wedge", c_green_accent)
    add_metric_card(s7, 3.8, 2.2, 2.7, 1.3, ">82%", "Gross Software Margin", c_green_accent)
    add_metric_card(s7, 6.8, 2.2, 2.7, 1.3, "$1.5M ARR", "Target: 100 Audit Conversions", c_cyan_accent)
    add_metric_card(s7, 9.8, 2.2, 2.7, 1.3, ">125%", "Target Net Revenue Retention", c_cyan_accent)

    add_bullet_card(s7, 0.8, 3.8, 11.7, 2.8, [
        "The $1,500 48-Hour SHADOW Audit: Drop-in staging deployment. Generates a quantified failure and token waste report with zero production risk.",
        "PLG Self-Serve Control Plane ($500–$2,000/mo): Hosted Cloud Run SaaS for growing agent teams requiring multi-tenant dashboards and automated evals.",
        "Enterprise VPC Deployment ($50K–$250K ACV): On-prem / private GCP VPC deployment for regulated financial, telecom, and healthcare institutions.",
        "Unicorn Unit Economics: >82% gross software margin via in-process CPU hot-path and 10% Gemini Flash sampling.",
    ])
    add_footer_badge(s7, "Target Startups: Concrete outreach pipeline targeting Series Seed–B teams in Customer Support, FinTech, and Coding.")

    # ==================== SLIDE 8: GOOGLE ECOSYSTEM CO-SELL ====================
    s8 = prs.slides.add_slide(blank_layout)
    bg8 = s8.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
    bg8.fill.solid()
    bg8.fill.fore_color.rgb = c_bg_dark
    bg8.line.fill.background()

    add_header(s8, "Strategic Google Ecosystem Co-Sell", "Google Cloud & AI-First Program Alignment", "TraceOps de-risks enterprise production adoption of Gemini, Cloud Run, and ADK.")
    add_metric_card(s8, 0.8, 2.2, 2.7, 1.3, "$350K", "Target AI-First Cloud Credits", c_green_accent)
    add_metric_card(s8, 3.8, 2.2, 2.7, 1.3, "$2.0M", "Accel Atoms + Google AIFF Target", c_cyan_accent)
    add_metric_card(s8, 6.8, 2.2, 2.7, 1.3, "asia-south1", "Production Cloud Run Region", c_cyan_accent)
    add_metric_card(s8, 9.8, 2.2, 2.7, 1.3, "0 PII", "Scrubbed Cloud Trace Egress", c_green_accent)

    add_bullet_card(s8, 0.8, 3.8, 11.7, 2.8, [
        "Gemini 3.5 Flash Lite & Gemini 3.8 Flash Consumption: High-frequency out-of-band span root-cause grading and offline centroid baseline generation.",
        "Google Cloud Run & Cloud SQL Infrastructure: Serverless engine deployed in asia-south1 alongside Cloud SQL (PostgreSQL + pgvector).",
        "Google Cloud Trace Integration: First-class OTel integration streams scrubbed agent governance spans directly into Google Cloud Trace.",
        "Google for Startups Cloud Program (AI-First): Up to $350K credits directly accelerates continuous evaluation throughput for 100+ audit partners.",
    ])
    add_footer_badge(s8, "Warm Google Connections: Harsh Sharma (6X GCP, Senior Cloud Eng) · Enisha Kalita (Google for Startups India)")

    # ==================== SLIDE 9: 30-DAY ROADMAP ====================
    s9 = prs.slides.add_slide(blank_layout)
    bg9 = s9.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
    bg9.fill.solid()
    bg9.fill.fore_color.rgb = c_bg_dark
    bg9.line.fill.background()

    add_header(s9, "Execution Timeline", "30-Day Technical & Commercial Roadmap", "From verified prototype to multi-tenant enterprise control plane.")
    add_metric_card(s9, 0.8, 2.2, 2.7, 1.3, "Day 7", "Public PyPI v0.2.0 Release", c_cyan_accent)
    add_metric_card(s9, 3.8, 2.2, 2.7, 1.3, "Day 14", "Distributed Redis Clustering", c_cyan_accent)
    add_metric_card(s9, 6.8, 2.2, 2.7, 1.3, "Day 21", "1-Line MCP & ADK Wrappers", c_cyan_accent)
    add_metric_card(s9, 9.8, 2.2, 2.7, 1.3, "Day 30", "First 3 Paid Staging Audits", c_green_accent)

    add_bullet_card(s9, 0.8, 3.8, 11.7, 2.8, [
        "Week 1 (Packaging & PyPI): Publish traceops v0.2.0 on PyPI; merge external OSS test proofs (agentest PR #73); rotate testing credentials.",
        "Week 2 (Multi-Instance Clustering): Wire Memorystore Redis cluster in CI; enforce distributed sliding-window rate limits across auto-scaled Cloud Run containers.",
        "Week 3 (Native MCP & Google ADK Middleware): Ship 1-line wrapper traceops.mcp for FastMCP servers and traceops.adk for Google GenAI agents.",
        "Week 4 (Initial 3 Paid Audits): Complete first 3 live staging audits across target FinTech and Support startups; publish anonymized case studies.",
    ])
    add_footer_badge(s9, "Relentless Execution: Verified engineering gates, zero-fabrication metrics, and transparent timelines.")

    # ==================== SLIDE 10: LEADERSHIP & CONTACT ====================
    s10 = prs.slides.add_slide(blank_layout)
    bg10 = s10.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
    bg10.fill.solid()
    bg10.fill.fore_color.rgb = c_bg_dark
    bg10.line.fill.background()

    add_header(s10, "Deterministic Systems", "Leadership & Contact Information", "Building the deterministic runtime safety standard for enterprise autonomous agents.")
    add_metric_card(s10, 0.8, 2.2, 2.7, 1.3, "100%", "Founder Codebase Ownership", c_green_accent)
    add_metric_card(s10, 3.8, 2.2, 2.7, 1.3, "Apache 2.0", "Permissive Open-Source Core", c_cyan_accent)
    add_metric_card(s10, 6.8, 2.2, 2.7, 1.3, "asia-south1", "Active Production Deployment", c_green_accent)
    add_metric_card(s10, 9.8, 2.2, 2.7, 1.3, "Alwar / Jaipur", "Base of Operations (India)", c_cyan_accent)

    add_bullet_card(s10, 0.8, 3.8, 11.7, 2.8, [
        "Yash Sharma (Founder & Systems Architect): Solo technical architect operating from Alwar/Jaipur, India. 100% codebase ownership and execution.",
        "Namrataa Sharma (Silent Operations Partner): Logistics, enterprise onboarding compliance, and audit contract administration.",
        "Retired Biostatistician (Statistical Advisor): Calibrating alpha <= 1% false discovery rate bounds on policy centroid drift scoring.",
        "GitHub Repository: github.com/yashh-stack/traceops-ai (Apache 2.0 Open Source SDK)",
    ])
    add_footer_badge(s10, "Live Production Engine: https://traceops-ai-engine-5l2wymqnga-el.a.run.app")

    prs.save(output_pptx_path)
    print(f"✅ Successfully compiled 10-slide PowerPoint presentation to: {output_pptx_path}")


# ==============================================================================
# PART 2: REPORTLAB LANDSCAPE PDF BUILDER (.pdf)
# ==============================================================================

def create_pdf_deck(output_pdf_path: str) -> None:
    doc = SimpleDocTemplate(
        output_pdf_path,
        pagesize=landscape(letter),
        leftMargin=0.5 * 72,
        rightMargin=0.5 * 72,
        topMargin=0.4 * 72,
        bottomMargin=0.4 * 72,
    )

    styles = getSampleStyleSheet()

    c_blue = colors.HexColor("#1A73E8")
    c_dark = colors.HexColor("#0F172A")
    c_card_bg = colors.HexColor("#1E293B")
    c_border = colors.HexColor("#334155")
    c_cyan = colors.HexColor("#00E5FF")
    c_green = colors.HexColor("#10B981")
    c_text = colors.white
    c_muted = colors.HexColor("#94A3B8")

    title_style = ParagraphStyle("S_Title", fontName="Helvetica-Bold", fontSize=18, leading=22, textColor=c_text)
    category_style = ParagraphStyle("S_Cat", fontName="Helvetica-Bold", fontSize=9, leading=11, textColor=c_cyan)
    sub_style = ParagraphStyle("S_Sub", fontName="Helvetica", fontSize=9.5, leading=13, textColor=c_muted)
    body_style = ParagraphStyle("S_Body", fontName="Helvetica", fontSize=9, leading=13, textColor=c_text)
    metric_num_style = ParagraphStyle("S_MNum", fontName="Helvetica-Bold", fontSize=16, leading=18, textColor=c_cyan, alignment=1)
    metric_lbl_style = ParagraphStyle("S_MLbl", fontName="Helvetica", fontSize=7.5, leading=9.5, textColor=c_muted, alignment=1)
    badge_style = ParagraphStyle("S_Badge", fontName="Helvetica-Bold", fontSize=8.5, leading=11, textColor=c_cyan)

    story = []

    slides_data = [
        {
            "cat": "Enterprise Multi-Agent Runtime Governance",
            "title": "TraceOps AI",
            "sub": "Sub-15 ms In-Process CPU Circuit-Breaker for Autonomous Agent Fleets",
            "metrics": [("1.44 ms", "Linux CI p95 Hot-Path"), ("0.0244 ms", "Tier-1 Loop Interception"), ("105.54x", "Speedup vs. 152 ms SLM"), ("0.00%", "Cloud Run Error Rate")],
            "points": [
                'Architectural Law: "LLMs advise; the deterministic state machine decides."',
                "Pairs an Apache 2.0 in-process CPU guard with asynchronous Gemini 3.5 Flash Lite evaluation and native Google Cloud Trace export.",
                "Founder: Yash Sharma (Alwar/Jaipur, India) | Team: Deterministic Systems | Live on Cloud Run in asia-south1.",
                "Target Programs: Google for Startups Cloud Program (AI-First: $350K credits) · Accel Atoms + Google AI Futures Fund ($2M).",
            ],
            "badge": "Verified Production Proof: 1.44 ms Linux CI p95 · 18/18 pytest passing · Zero CVEs · Live on Google Cloud Run"
        },
        {
            "cat": "Synchronous Failures vs. Post-Hoc Visibility",
            "title": "The Autonomous Agent Reliability Crisis",
            "sub": "Agents fail in flight; existing observability tools only record the damage after token burn.",
            "metrics": [("40%", "Agents Decommissioned (Gartner)"), ("83%", "Fear Consequences (Splunk)"), ("60%", "Billing Spikes (Splunk)"), ("152 ms", "Heavy SLM Latency Penalty")],
            "points": [
                "Recursive Tool-Call Storms: Minor API schema errors send agents into 10+ identical retry loops, burning hundreds of dollars in seconds.",
                "Post-Hoc Blindness: Incumbent tools (LangSmith, Langfuse, Arize) log traces after the rogue action has already executed.",
                "The 152 ms Latency Trap: Model-based guardrails (NeMo, Guardrails AI) add ~152 ms per turn, destroying real-time conversational SLAs.",
                "Gartner Projection (2026): Over 40% of enterprise agentic AI projects will be canceled or decommissioned by 2027 due to governance failures.",
            ],
            "badge": "Cisco/Splunk 2026 Report: 83% of Enterprises Fear Unintended Agent Consequences"
        },
        {
            "cat": "The Architectural Shift",
            "title": "TraceOps AI 3-Tier Architecture",
            "sub": "Decoupling deterministic sub-15 ms CPU enforcement from out-of-band AI evaluation.",
            "metrics": [("0.0244 ms", "Deterministic Loop Catch"), ("1.44 ms", "Semantic Drift Scorer p95"), ("0 ms", "Tier-3 Hot-Path Blocking"), ("205 MiB", "Hardened Non-Root Container")],
            "points": [
                "Tier 1 (Deterministic CPU Guard): In-process cycle detector executes in 0.0146 ms (Linux CI) / 0.0244 ms (local). Enforces duplicate call limits (max 3), USD cost ceilings, token caps, least-privilege allowlists, and PII scrubbing before any trace egresses.",
                "Tier 2 (Semantic Drift Scorer): In-memory quantized embedding centroid evaluation (1.32 ms p50 / 1.44 ms p95). Detects trajectory hijacking without synchronous network hops, with optional Cloud SQL (PostgreSQL + pgvector) sync.",
                "Tier 3 (Async OTel Judge & Cloud Trace): Non-blocking BatchSpanProcessor samples 100% of HALT events and 10% of nominal traces. Asynchronously evaluates spans using Gemini 3.5 Flash Lite (0 ms hot-path impact) and streams to Google Cloud Trace.",
                "Distributed Storage Adapter: Pluggable store providing thread-safe bounded LRU+TTL in-memory cache with graceful Redis clustering fallback for multi-instance Cloud Run concurrency.",
            ],
            "badge": "Universal SDK: Drop-in 1-line guard for LangGraph, AutoGen, CrewAI, FastMCP, and Google GenAI ADK"
        },
        {
            "cat": "Zero-Fabrication Verification Contract",
            "title": "Verified Production Telemetry",
            "sub": "All latency, security, and infrastructure metrics benchmarked on live Linux CI and Google Cloud Run.",
            "metrics": [("18 / 18", "Passing Adversarial Tests"), ("0 CVEs", "Clean Supply Chain Audit"), ("100 / 100", "HTTP 200 OK on Cloud Run"), ("105.54x", "Faster than 152 ms SLM")],
            "points": [
                "Hot-Path Latency: p50 1.32 ms · p95 1.44 ms · p99 1.54 ms on Linux CI (10.4x margin under 15.0 ms SLO).",
                "Adversarial Test Suite: 18/18 passing pytest test suite (0 warnings, 5.41s execution) testing loop kills, shadow logging, and OTel fail-open.",
                "Zero-Vulnerability Posture: 0 ruff errors · 0 mypy/pyright type errors · 0 bandit SAST warnings · 0 pip-audit supply chain CVEs.",
                "Live Cloud Run Performance: 100/100 HTTP 200 OK (0.00% error rate), p50 93.77 ms, p95 125.31 ms across public WAN in asia-south1.",
            ],
            "badge": "Automated GCP CI/CD: GitHub Actions OIDC WIF → Artifact Registry → Cloud Run Canary Promotion"
        },
        {
            "cat": "Surging Demand (2026–2035)",
            "title": "Market Sizing & Macro Expansion",
            "sub": "Autonomous agents represent the fastest growing compute and governance category in enterprise AI.",
            "metrics": [("$1.68B", "Agent Observability (2026)"), ("$8.62B", "Agent Observability (2031)"), ("$26.3B", "Agentic Observability (2035)"), ("$4.80B", "Securing AI Market (2027)")],
            "points": [
                "Agent Observability & Governance Market: $1.68B (2026) growing to $8.62B by 2031 at 38.69% CAGR (Mordor Intelligence).",
                "Long-Term Expansion: Projected to surge to $26.3B by 2035 at a 35.8% CAGR (Globe Market Research, 2026).",
                "Enterprise Security Expansion: Gartner forecasts the Securing AI market to reach $4.80B by 2027.",
                "Bottom-Up Serviceable Obtainable Market (SOM): 100 enterprise agent teams @ $15K ACV = $1.5M ARR (Year 1–2), scaling toward $100M+ ARR across 1,000+ enterprise VPC accounts.",
            ],
            "badge": "Macro Tailwind: 50M+ Enterprise Agents Active in 2026 (Microsoft Agent 365 / Google Cloud ADK)"
        },
        {
            "cat": "2026 Competitive Landscape",
            "title": "TraceOps AI vs. Incumbent Ecosystem",
            "sub": "Upstream in-process deterministic execution vs. post-hoc observability and slow SLMs.",
            "metrics": [("$3.0B", "LangSmith (CapitalG Nov 2026)"), ("$915M", "Arize (Dynatrace Aug 2026)"), ("1.44 ms", "TraceOps CPU Execution"), ("152 ms", "NeMo / Guardrails SLM Hop")],
            "points": [
                "vs. LangSmith ($3B Series C, Nov 2026) & Langfuse (ClickHouse AI Gateway): Post-hoc tracing only. TraceOps halts loops upstream in 1.44 ms and forwards clean, scrubbed OTel spans.",
                "vs. Arize AI ($915M Dynatrace acquisition, Aug 2026) & Datadog: Heavy APM footprint with high span costs. TraceOps stops loop storms at source, preventing thousands in APM waste.",
                "vs. NVIDIA NeMo & Guardrails AI: Heavy SLMs injecting ~152 ms latency. TraceOps runs in 1.44 ms on CPU with zero GPU cost.",
                "vs. LiteLLM & Portkey Gateways: Network proxies blind to in-process tool loops. TraceOps guards Python memory and tool execution directly.",
            ],
            "badge": "Structural Wedge: Sits upstream of LangSmith and Datadog; de-risks agent execution before telemetry egress."
        },
        {
            "cat": "Frictionless Enterprise Adoption",
            "title": "Commercialization & Bottom-Up Flywheel",
            "sub": "Converting zero-risk staging discovery audits into long-term enterprise VPC contracts.",
            "metrics": [("$1,500", "48-Hour Staging Audit Wedge"), (">82%", "Gross Software Margin"), ("$1.5M ARR", "Target: 100 Audit Conversions"), (">125%", "Target Net Revenue Retention")],
            "points": [
                "The $1,500 48-Hour SHADOW Audit: Drop-in staging deployment. Generates a quantified failure and token waste report with zero production risk.",
                "PLG Self-Serve Control Plane ($500–$2,000/mo): Hosted Cloud Run SaaS for growing agent teams requiring multi-tenant dashboards and automated evals.",
                "Enterprise VPC Deployment ($50K–$250K ACV): On-prem / private GCP VPC deployment for regulated financial, telecom, and healthcare institutions.",
                "Unicorn Unit Economics: >82% gross software margin via in-process CPU hot-path and 10% Gemini Flash sampling.",
            ],
            "badge": "Target Startups: Concrete outreach pipeline targeting Series Seed–B teams in Customer Support, FinTech, and Coding."
        },
        {
            "cat": "Strategic Google Ecosystem Co-Sell",
            "title": "Google Cloud & AI-First Program Alignment",
            "sub": "TraceOps de-risks enterprise production adoption of Gemini, Cloud Run, and ADK.",
            "metrics": [("$350K", "Target AI-First Cloud Credits"), ("$2.0M", "Accel Atoms + Google AIFF Target"), ("asia-south1", "Production Cloud Run Region"), ("0 PII", "Scrubbed Cloud Trace Egress")],
            "points": [
                "Gemini 3.5 Flash Lite & Gemini 3.8 Flash Consumption: High-frequency out-of-band span root-cause grading and offline centroid baseline generation.",
                "Google Cloud Run & Cloud SQL Infrastructure: Serverless engine deployed in asia-south1 alongside Cloud SQL (PostgreSQL + pgvector).",
                "Google Cloud Trace Integration: First-class OTel integration streams scrubbed agent governance spans directly into Google Cloud Trace.",
                "Google for Startups Cloud Program (AI-First): Up to $350K credits directly accelerates continuous evaluation throughput for 100+ audit partners.",
            ],
            "badge": "Warm Google Connections: Harsh Sharma (6X GCP, Senior Cloud Eng) · Enisha Kalita (Google for Startups India)"
        },
        {
            "cat": "Execution Timeline",
            "title": "30-Day Technical & Commercial Roadmap",
            "sub": "From verified prototype to multi-tenant enterprise control plane.",
            "metrics": [("Day 7", "Public PyPI v0.2.0 Release"), ("Day 14", "Distributed Redis Clustering"), ("Day 21", "1-Line MCP & ADK Wrappers"), ("Day 30", "First 3 Paid Staging Audits")],
            "points": [
                "Week 1 (Packaging & PyPI): Publish traceops v0.2.0 on PyPI; merge external OSS test proofs (agentest PR #73); rotate testing credentials.",
                "Week 2 (Multi-Instance Clustering): Wire Memorystore Redis cluster in CI; enforce distributed sliding-window rate limits across auto-scaled Cloud Run containers.",
                "Week 3 (Native MCP & Google ADK Middleware): Ship 1-line wrapper traceops.mcp for FastMCP servers and traceops.adk for Google GenAI agents.",
                "Week 4 (Initial 3 Paid Audits): Complete first 3 live staging audits across target FinTech and Support startups; publish anonymized case studies.",
            ],
            "badge": "Relentless Execution: Verified engineering gates, zero-fabrication metrics, and transparent timelines."
        },
        {
            "cat": "Deterministic Systems",
            "title": "Leadership & Contact Information",
            "sub": "Building the deterministic runtime safety standard for enterprise autonomous agents.",
            "metrics": [("100%", "Founder Codebase Ownership"), ("Apache 2.0", "Permissive Open-Source Core"), ("asia-south1", "Active Production Deployment"), ("Alwar / Jaipur", "Base of Operations (India)")],
            "points": [
                "Yash Sharma (Founder & Systems Architect): Solo technical architect operating from Alwar/Jaipur, India. 100% codebase ownership and execution.",
                "Namrataa Sharma (Silent Operations Partner): Logistics, enterprise onboarding compliance, and audit contract administration.",
                "Retired Biostatistician (Statistical Advisor): Calibrating alpha <= 1% false discovery rate bounds on policy centroid drift scoring.",
                "GitHub Repository: github.com/yashh-stack/traceops-ai (Apache 2.0 Open Source SDK)",
            ],
            "badge": "Live Production Engine: https://traceops-ai-engine-5l2wymqnga-el.a.run.app"
        },
    ]

    for idx, slide_info in enumerate(slides_data):
        if idx > 0:
            story.append(PageBreak())

        # Header block
        story.append(Paragraph(slide_info["cat"].upper(), category_style))
        story.append(Paragraph(slide_info["title"], title_style))
        story.append(Paragraph(slide_info["sub"], sub_style))
        story.append(HRFlowable(width="100%", thickness=1, color=c_blue, spaceBefore=4, spaceAfter=8))

        # Metrics Table (4 columns)
        m_row = []
        for val, lbl in slide_info["metrics"]:
            cell = [
                Paragraph(val, metric_num_style),
                Paragraph(lbl, metric_lbl_style),
            ]
            m_row.append(cell)
        m_table = Table([m_row], colWidths=[2.5 * 72, 2.5 * 72, 2.5 * 72, 2.5 * 72])
        m_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), c_card_bg),
            ("BOX", (0, 0), (-1, -1), 1, c_border),
            ("INNERGRID", (0, 0), (-1, -1), 0.5, c_border),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ]))
        story.append(m_table)
        story.append(Spacer(1, 10))

        # Points Card Table
        p_cells = [[Paragraph(f"•   {p}", body_style)] for p in slide_info["points"]]
        p_table = Table(p_cells, colWidths=[10.0 * 72])
        p_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), c_card_bg),
            ("BOX", (0, 0), (-1, -1), 1, c_border),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ("LEFTPADDING", (0, 0), (-1, -1), 12),
            ("RIGHTPADDING", (0, 0), (-1, -1), 12),
        ]))
        story.append(p_table)
        story.append(Spacer(1, 10))

        # Footer Badge
        story.append(Paragraph(f"⚡ {slide_info['badge']}", badge_style))

    doc.build(story)
    print(f"✅ Successfully compiled 10-slide Landscape PDF to: {output_pdf_path}")


if __name__ == "__main__":
    base_dir = r"C:\Users\yashs\Projects\traceops-ai\pitch"
    out_pptx = os.path.join(base_dir, "TraceOps_AI_Google_and_Investor_Deck_v2.pptx")
    out_pdf = os.path.join(base_dir, "TraceOps_AI_Google_and_Investor_Deck_v2.pdf")

    create_pptx_deck(out_pptx)
    create_pdf_deck(out_pdf)
