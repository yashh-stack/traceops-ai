# TraceOps AI: Founder Program, Incorporation & Accelerator Checklist

> **Operators:** Yash Sharma & Namrataa | **Entity:** TraceOps AI (India Pvt Ltd + Global SaaS)  
> **Rule:** Never submit generic AI-slop applications. Anchor every submission on verified metrics (`0.0267 ms` Tier 1, `1.44 ms` CI / `4.73 ms` p95 Tier 2, `152 ms` GPU SLM baseline, `0 ms` Tier 3).

---

## 1. Google for Startups Cloud Program (Start vs. AI Scale — Up to $350,000 Credits)

### Tier Comparison (Live Verified Dec 2, 2026 via `cloud.google.com/startup`)
| Track | Credit Allocation | Key Eligibility Gate |
| :--- | :--- | :--- |
| **Start Tier** | **$2,000** (valid 1 year) | Founded within 24 months; working MVP, clear business model, plans to seek VC; no VC/SAFE required yet |
| **Scale Tier** | **Up to $200,000** (Y1: 100% up to $100K; Y2: 20% up to $100K) | Founded within 5 years; verifiable **Pre-Seed/Seed (≤5 yrs)** or **Series A (≤12 mos)** from institutional VC / SAFE (angel, F&F, grants disqualified) |
| **Scale AI / AI-First Tier** | **Up to $350,000** (Y1: 100% up to $250K; Y2: 20% up to $100K) | Same VC/SAFE requirement + **uses or plans to use Gemini/Gemma** as primary product foundation + `<= $5,000` prior GCP credits |

### Pre-Submission Hard Gates (Live Anti-Rejection Audit — Dec 2, 2026)
- [ ] **Resolve `traceops.ai` Domain & Website Blocker (CRITICAL):** `traceops.ai` is currently registered (Dynadot, Apr 2026–Apr 2028) and renders a **Google Sites "Coming Soon!" placeholder** with **no MX records**. Google explicitly rejects placeholder or AI-generated sites. Either replace the `traceops.ai` Google Site with a real product/team/company site (or use `traceops.dev` / `gettraceops.ai`).
- [ ] **Custom Domain Email & MX Records:** Application MUST use `yash@<companydomain>.com` (not `@gmail.com`), and that `@companydomain.com` user MUST own/administer the **18-character GCP Billing Account ID** (`Console -> Billing -> Manage your billing account`).
- [ ] **Live Cloud Run Workload:** Active `asia-south1` Cloud Run service (`/_stcore/health` returning `200 OK`) consuming Vertex AI / Gemini Flash Lite.
- [ ] **Stage Strategy:** Apply for **Start Tier ($2,000)** immediately once website + `@domain` email are live; upgrade to **Scale AI ($350,000)** immediately upon closing first institutional VC / SAFE check (or via approved partner/accelerator referral).
- [ ] **Executive Dossier Attached:** Attach `TraceOps_AI_Google_Startup_Cloud_Program_Dossier.pdf` + warm intro via Enisha Kalita (Google for Startups India) & Harsh Sharma (6X GCP).

---

## 2. India Incorporation, DPIIT Recognition & SISFS (Startup India)

### 2.1 Private Limited Incorporation (2 Directors: Yash + Namrataa)
- [ ] **Digital Signature Certificate (DSC):** Class-3 DSC issued for both **Yash** and **Namrataa**.
- [ ] **Director Identification Number (DIN):** Obtain/apply via SPICe+ Part B (up to 3 DINs can be allotted inline during incorporation).
- [ ] **Name Reservation (SPICe+ Part A):** Reserve `TraceOps AI Private Limited` (check MCA & IP India trademark conflicts first).
- [ ] **SPICe+ Part B (INC-32) + e-MOA (INC-33) + e-AOA (INC-34):** File with MCA including registered office proof (NOC + utility bill), capital structure, and **AGILE-PRO-S** (GST/EPFO/ESIC/Bank Account/PAN/TAN).
- [ ] **Post-Incorporation:** Receive Certificate of Incorporation (COI), PAN, TAN, and open corporate current bank account.

### 2.2 Startup India DPIIT Recognition
- [ ] Register on `startupindia.gov.in` using the Pvt Ltd COI, PAN, and director details (Yash + Namrataa).
- [ ] Submit **DPIIT Recognition** application with:
  - [ ] Brief on innovation/scalability (deterministic `<15 ms` agent circuit-breaker vs `152 ms` GPU SLMs).
  - [ ] Live website URL, GitHub repository, and pitch deck.
- [ ] Download **DPIIT Recognition Certificate** (unlocks tax exemptions, self-certification, and IP rebates).

### 2.3 Startup India Seed Fund Scheme (SISFS) — **CLOSED (Dec 2, 2026 Status)**
> [!WARNING]
> Live portal `seedfund.startupindia.gov.in` displays **Final Notice (Extended)**: last date for startups to apply under SISFS was **31 May 2026**; incubator selection ended **30 June 2026**. Monitor for SISFS 2.0 / state-level seed schemes (e.g., iStart Rajasthan / Karnataka Elevate) instead of relying on SISFS.
- Historical Terms (if reopened / state equivalent): **Up to Rs. 20 Lakhs Grant** (PoC/trials) + **Up to Rs. 50 Lakhs Debt/Convertible** (<= repo rate, <= 60 mos) for DPIIT-recognised startups `<= 2 yrs` old with `>= 51%` Indian shareholding.

### 2.4 IP India Trademark Rebate (50% Fee Reduction)
- [ ] Link **DPIIT Recognition Certificate** on the IP India e-filing portal to claim the **50% official fee rebate** (and 80% rebate on patent filings if pursued).
- [ ] File `TRACEOPS AI` wordmark + logo under:
  - [ ] **Class 9:** Downloadable software, SDKs, runtime security/circuit-breaker software.
  - [ ] **Class 42:** SaaS, cloud-based AI observability, runtime evaluation, and control-plane services.

---

## 3. Global & Tier-1 Accelerator Applications (Live Verified Dec 2, 2026)

| Program | Live Status (Dec 2, 2026) | Core Checklist & Differentiation Hook |
| :--- | :--- | :--- |
| **Y Combinator (`ycombinator.com/apply`)** | **W27 Late Applications Open** (on-time was Nov 2, 2026; Early Decision open for S27/F27) | - [ ] 1-min unedited founder video (Yash + Namrataa: clear technical split)<br>- [ ] Live Cloud Run demo + `pip install` quickstart<br>- [ ] Concrete customer audit pipeline (`$1.5K` audits -> SaaS) |
| **South Park Commons (`southparkcommons.com/apply`)** | **Residency & Funding Open** (Spring 2027 Fellowship opens later) | - [ ] Deep-tech thesis memo: why probabilistic guardrails fail multi-hop agents (`760 ms` latency wall)<br>- [ ] Emphasize statistical rigor (Youden's $J$, Mahalanobis, CUSUM $\alpha \le 0.01$) |
| **Peak XV Surge (`surge.peakxv.com/reach-out`)** | **Open (Rolling)** ($0.5M+ seed program) | - [ ] Clear 4-stage revenue ladder (`$1.5K` audit -> `$50K–$250K` Enterprise VPC)<br>- [ ] Unit economics (>82% gross margin) + India-to-Global GTM |
| **Accel Atoms (`atoms.accel.com`)** | **Closed / Newsletter Only** (AI Cohort 2026 kicked off Mar 2026) | - [ ] Native Google Cloud + Gemini + ADK/MCP integration proof<br>- [ ] Warm-intro track for next AI Cohort via Google/Accel network |
| **Antler India (`india.antler.co` / `antler.co/pitch`)** | **Open (Rolling)** *(Note: `antler.in` is a domain-for-sale lander—use `india.antler.co`)* | - [ ] Co-founder alignment (Yash + Namrataa), validated Mom Test discovery notes, and first 3 design-partner LOIs |
