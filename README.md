<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:FDE047,45:FF3269,100:4C1D95&height=230&section=header&text=Zippto%20Night%20Owl&fontSize=62&fontColor=ffffff&fontAlignY=40&desc=Night%20delivery%20economics%2C%20decoded&descAlignY=60&descSize=18&animation=fadeIn" width="100%" alt="Zippto Night Owl banner" />

<h1>Zippto Night Owl 🌙</h1>

<h3>Are 00:00–04:00 night orders making money — or quietly losing it?</h3>

<p>
A reproducible analytics case study for <b>Zippto</b>, a food-delivery platform that launched a
night-delivery window. It ships a hardened data pipeline, a 12-panel interactive dashboard, a
randomised-experiment readout, an auto-generated CFO memo, and an AI analyst that writes its own SQL.
</p>

<!-- Status badges -->
<a href="https://zippto-night-delivery-service.streamlit.app/"><img src="https://img.shields.io/badge/Live_Demo-Streamlit_Cloud-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" alt="Live demo" /></a>
<img src="https://img.shields.io/badge/Data-316,981_orders-4C1D95?style=for-the-badge" alt="316,981 orders" />
<img src="https://img.shields.io/badge/Cities-4-6D28D9?style=for-the-badge" alt="4 cities" />
<img src="https://img.shields.io/badge/Weeks-16-7C3AED?style=for-the-badge" alt="16 weeks" />
<img src="https://img.shields.io/badge/version-1.0.0-FDE047?style=for-the-badge&labelColor=2E0854" alt="version" />

<br/><br/>

<!-- CTA buttons -->
<a href="https://zippto-night-delivery-service.streamlit.app/"><img src="https://img.shields.io/badge/🚀_Live_Demo-6D28D9?style=for-the-badge" alt="Live Demo" /></a>
<a href="docs/REPORT.md"><img src="https://img.shields.io/badge/📄_Report-4C1D95?style=for-the-badge" alt="Report" /></a>
<a href="docs/CFO_MEMO.md"><img src="https://img.shields.io/badge/💰_CFO_Memo-FF3269?style=for-the-badge" alt="CFO Memo" /></a>
<a href="#-quick-start"><img src="https://img.shields.io/badge/⚡_Quick_Start-1E1B4B?style=for-the-badge" alt="Quick Start" /></a>
<a href="https://github.com/girish-indurkar/Zippto"><img src="https://img.shields.io/badge/⭐_GitHub_Repo-181717?style=for-the-badge&logo=github&logoColor=white" alt="GitHub" /></a>

<br/>

<img src="https://readme-typing-svg.demolab.com?font=Inter&weight=600&size=20&pause=1200&color=C4B5FD&center=true&vCenter=true&width=760&lines=Clean+340%2C249+raw+rows+down+to+316%2C981+delivered+orders;Prove+unit+economics+per+hour+band+and+city;Run+a+randomised+free-delivery+experiment;Let+an+LLM+write+SQL+against+a+read-only+DuckDB" alt="typing" />

</div>

---

<div align="center">

### The verdict, in one screen

| Metric (since launch) | 🌙 Night | ☀️ Day | Signal |
|:--|--:|--:|:--|
| Contribution margin / order | **−₹21.52** | **+₹97.17** | 🔴 Night loses money |
| Orders | 29,343 | 144,383 | — |
| Average order value | ₹475.08 | ₹575.30 | 🔻 Lower basket at night |
| On-time delivery | 80.31% | 66.58% | 🟢 Nights are easier to serve |
| Refund rate | 2.72% | 1.81% | 🔻 Slightly higher |
| Repeat rate (night buyers) | 85.72% | — | 🟢 Habit forming |

> **Decision shipped with this analysis:** end free delivery, **stop night delivery in Gurugram and Hyderabad**, and keep **Bengaluru and Mumbai** on a 4-week trial with a hard stop rule.

</div>

> [!IMPORTANT]
> **Night share of orders is 16.89%.** Demand is real and the repeat rate is high — but after the ₹2,300 per-store-per-night fixed cost, every night order in every city is contribution-margin negative. The randomised free-delivery offer raised order frequency by **+14.85%** while *lowering* margin per user by **₹12.48** (95% CI ₹10.80–14.16). Growth without margin is not growth.

---

## 📑 Table of Contents

| | | |
|:--|:--|:--|
| [✨ Features](#-features) | [🎥 Live Deployment](#-live-deployment) | [🏗 Architecture](#-architecture) |
| [🛠 Tech Stack](#-tech-stack) | [⚡ Quick Start](#-quick-start) | [📁 Project Structure](#-project-structure) |
| [🔐 Environment Variables](#-environment-variables) | [📖 API and AI Analyst](#-api-and-ai-analyst) | [🧪 Testing and Data Quality](#-testing-and-data-quality) |
| [🚀 Deployment](#-deployment) | [🤝 Contributing](#-contributing) | [❓ FAQ](#-faq) |
| [🔎 The 12 Business Questions](#-the-12-business-questions) | | |

---

## ✨ Features

<table>
<tr>
<td width="50%" valign="top">

### 🔭 Reproducible pipeline
One command cleans, joins, and models everything. DuckDB + pandas turn **340,249 raw rows** into an analysis-ready parquet — deterministically, every time.

</td>
<td width="50%" valign="top">

### 🧮 Unit-economics engine
Contribution margin per order, per hour band, per city — including the ₹2,300 night-store fixed cost allocated to each city-week. No vanity metrics.

</td>
</tr>
<tr>
<td width="50%" valign="top">

### 🧪 Causal readout
A real randomised experiment (20,902 control / 21,098 free-delivery) with SRM checks, intention-to-treat estimates, confidence intervals, p-values, and a novelty-decay curve.

</td>
<td width="50%" valign="top">

### 📊 12-panel dashboard
Streamlit + Plotly with global slicers (period, city, window, hour band, week, group, refunds) and click-through drill-down from **city → store → week**.

</td>
</tr>
<tr>
<td width="50%" valign="top">

### 🌙 A real night mode
Flip one toggle and the entire app becomes a starfield dark theme — charts, metrics, and inputs re-recoloured for low-light readability.

</td>
<td width="50%" valign="top">

### 🤖 Ask the Data analyst
Pick a model (Gemini, OpenAI, xAI Grok, or Groq), ask a question in plain English, and the agent writes **read-only SQL** that DuckDB executes against the parquet.

</td>
</tr>
<tr>
<td width="50%" valign="top">

### 📄 Auto-generated reports
The pipeline writes `docs/REPORT.md` and a CFO memo in markdown, then renders both to **PDF via Playwright** — no copy-paste.

</td>
<td width="50%" valign="top">

### 📱 Responsive & accessible
Mobile-first breakpoints, `prefers-reduced-motion` support, and a splash screen that respects user settings.

</td>
</tr>
</table>

<div align="right"><sub><a href="#zippto-night-owl">↑ Back to top</a></sub></div>

---

## 🎥 Live Deployment

<div align="center">

<a href="https://zippto-night-delivery-service.streamlit.app/"><img src="https://img.shields.io/badge/▶_Open_the_live_dashboard-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" alt="Open live dashboard" /></a>

<sub>Hosted on Streamlit Community Cloud · always on · no login required · mobile-friendly</sub>

</div>

| Environment | URL |
|:--|:--|
| 🟢 **Production (live)** | https://zippto-night-delivery-service.streamlit.app/ |
| 💻 Local development | `http://localhost:8501` (see [Quick Start](#-quick-start)) |
| 📦 Source repository | https://github.com/girish-indurkar/Zippto |

<div align="right"><sub><a href="#zippto-night-owl">↑ Back to top</a></sub></div>

---

## 🏗 Architecture

```mermaid
flowchart TB
    subgraph SRC["🗄️ Raw data · data/"]
        O[orders.csv]
        CU[customers.csv]
        ST[stores.csv]
        RI[riders.csv]
        EA[experiment_assignment.csv]
        CS[cost_sheet.json]
        RH[cost_rider_by_hour.csv]
    end

    subgraph PIPE["⚙️ Pipeline · pipeline/ · Python + DuckDB"]
        CL["clean_and_analyze.py<br/>normalize · dedupe · timezone · join costs"]
        EX["extra_analysis.py<br/>experiment · forecast · report"]
        PD["make_pdfs.py<br/>Playwright → PDF"]
    end

    subgraph OUT["📦 Artifacts · outputs/ · docs/"]
        PQ[(delivered_orders.parquet)]
        JS[JSON aggregates]
        DOC["REPORT.md · CFO_MEMO.pdf"]
    end

    subgraph APP["🖥️ Frontend · Streamlit + Plotly"]
        UI["Dashboard<br/>12 pages · slicers · drill-down<br/>night mode"]
        AI["AI Analyst<br/>NL → SQL → table"]
    end

    subgraph EXT["☁️ External services"]
        LLM["Gemini · OpenAI · xAI · Groq"]
    end

    O & CU & ST & RI & EA & CS & RH --> CL
    CL --> PQ
    PQ --> EX --> JS
    EX --> DOC
    DOC --> PD --> DOC
    PQ --> UI
    JS --> UI
    UI -- question --> AI
    AI -- "read-only SELECT" --> PQ
    AI <--> LLM

    classDef src fill:#EDE9FE,stroke:#6D28D9,color:#2E0854;
    classDef pipe fill:#FDE047,stroke:#B45309,color:#2E0854;
    classDef out fill:#FF3269,stroke:#9F1239,color:#fff;
    classDef app fill:#4C1D95,stroke:#2E0854,color:#fff;
    classDef ext fill:#22D3EE,stroke:#0E7490,color:#082F49;
    class SRC src; class PIPE pipe; class OUT out; class APP app; class EXT ext;
```

```mermaid
sequenceDiagram
    autonumber
    actor U as User
    participant D as Streamlit Dashboard
    participant A as AI Analyst (ai_agent.py)
    participant M as LLM Provider
    participant K as DuckDB (read-only)

    U->>D: "Night orders by city since launch"
    D->>A: question + verified context
    A->>M: system prompt + table schema
    M-->>A: { "answer", "sql" }
    A->>K: execute SELECT (external access disabled, ≤50 rows)
    K-->>A: result rows
    A-->>D: answer + SQL + table
    D-->>U: rendered table and query
```

> [!TIP]
> The AI analyst never sees write access. Only a single `SELECT`/`WITH` statement is allowed, `enable_external_access` is disabled, and the result is capped at 50 rows — so the model can explore, but never mutate or exfiltrate.

<div align="right"><sub><a href="#zippto-night-owl">↑ Back to top</a></sub></div>

---

## 🛠 Tech Stack

**Core runtime**

<img src="https://img.shields.io/badge/Python-3.13-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python" />
<img src="https://img.shields.io/badge/DuckDB-2.0-FFF000?style=flat-square&logo=duckdb&logoColor=black" alt="DuckDB" />
<img src="https://img.shields.io/badge/pandas-3.1-150458?style=flat-square&logo=pandas&logoColor=white" alt="pandas" />
<img src="https://img.shields.io/badge/NumPy-2.5-013243?style=flat-square&logo=numpy&logoColor=white" alt="NumPy" />
<img src="https://img.shields.io/badge/PyArrow-26-FF6F61?style=flat-square&logo=apache&logoColor=white" alt="PyArrow" />

**Statistics & modelling**

<img src="https://img.shields.io/badge/SciPy-1.18-8CAAE6?style=flat-square&logo=scipy&logoColor=white" alt="SciPy" />
<img src="https://img.shields.io/badge/Statsmodels-0.15-4B0082?style=flat-square" alt="Statsmodels" />

**Presentation & reporting**

<img src="https://img.shields.io/badge/Streamlit-1.69-FF4B4B?style=flat-square&logo=streamlit&logoColor=white" alt="Streamlit" />
<img src="https://img.shields.io/badge/Plotly-7.3-3F4F75?style=flat-square&logo=plotly&logoColor=white" alt="Plotly" />
<img src="https://img.shields.io/badge/Playwright-PDF-2EAD33?style=flat-square&logo=playwright&logoColor=white" alt="Playwright" />

**AI providers (Ask the Data)**

<img src="https://img.shields.io/badge/Gemini-8E75B2?style=flat-square&logo=googlegemini&logoColor=white" alt="Gemini" />
<img src="https://img.shields.io/badge/OpenAI-412991?style=flat-square&logo=openai&logoColor=white" alt="OpenAI" />
<img src="https://img.shields.io/badge/xAI_Grok-000000?style=flat-square&logo=x&logoColor=white" alt="xAI" />
<img src="https://img.shields.io/badge/Groq-F55036?style=flat-square&logo=fastapi&logoColor=white" alt="Groq" />

**Repository health**

<img src="https://img.shields.io/github/last-commit/girish-indurkar/Zippto?style=flat-square&color=6D28D9" alt="Last commit" />
<img src="https://img.shields.io/github/repo-size/girish-indurkar/Zippto?style=flat-square&color=4C1D95" alt="Repo size" />
<img src="https://img.shields.io/badge/OS-Windows_%7C_macOS_%7C_Linux-1E1B4B?style=flat-square" alt="Cross-platform" />

<div align="right"><sub><a href="#zippto-night-owl">↑ Back to top</a></sub></div>

---

## ⚡ Quick Start

### 1. Prerequisites

| Requirement | Version | Notes |
|:--|:--|:--|
| Python | **3.11+** (tested on 3.13) | `python --version` |
| pip / venv | bundled with Python | — |
| Git | any | to clone the repo |

### 2. Clone & install

```bash
git clone https://github.com/girish-indurkar/Zippto.git
cd Zippto

python -m venv .venv
# Windows (PowerShell)
.venv\Scripts\Activate.ps1
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
```

### 3. Environment variables *(optional)*

Only needed for the **Ask the Data** chatbot. Copy the sample file and add one key:

```bash
cp .env.example .env.local
```

```dotenv
# Pick one — either works:
GEMINI_API_KEY=your_google_ai_studio_key
OPENAI_API_KEY=your_openai_key
```

### 4. Run the pipeline

```bash
python pipeline/clean_and_analyze.py   # data/      -> outputs/ (parquet + JSON)
python pipeline/extra_analysis.py      # outputs/   -> docs/REPORT.md + extra JSON
```

### 5. Launch the dashboard

```bash
streamlit run streamlit_app.py
```

Open **http://localhost:8501** 🎉

<details>
<summary><b>🧱 Optional — rebuild the PDF reports</b></summary>

<br/>

PDF rendering uses Playwright's headless Chromium. Install the browser once:

```bash
python -m playwright install chromium
python pipeline/make_pdfs.py           # docs/*.md -> docs/REPORT.pdf + docs/CFO_MEMO.pdf
```

</details>

<details>
<summary><b>🐳 Docker setup</b></summary>

<br/>

The image runs the dashboard. Build once, run anywhere.

**`Dockerfile`**

```dockerfile
FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

RUN apt-get update \
 && apt-get install -y --no-install-recommends curl \
 && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8501

HEALTHCHECK CMD curl --fail http://localhost:8501/_stcore/health || exit 1

ENTRYPOINT ["streamlit", "run", "streamlit_app.py", \
            "--server.port=8501", "--server.address=0.0.0.0"]
```

```bash
docker build -t zippto-night-owl .
docker run -p 8501:8501 --env-file .env.local zippto-night-owl
```

Then open **http://localhost:8501**.

</details>

> [!WARNING]
> Commit the `data/` and `outputs/` folders if you deploy to Streamlit Community Cloud — the dashboard reads them directly at runtime. They are intentionally tracked for this reason.

<div align="right"><sub><a href="#zippto-night-owl">↑ Back to top</a></sub></div>

---

## 📁 Project Structure

```text
Zippto/
├── streamlit_app.py            # 🖥️  The 12-page dashboard (UI, slicers, night mode, charts)
├── ai_agent.py                 # 🤖  Ask-the-Data analyst: NL → SQL → read-only DuckDB query
├── requirements.txt            # 📦  Pinned Python dependencies
├── .env.example                # 🔐  Template for optional AI provider keys
│
├── pipeline/                   # ⚙️  Deterministic, reproducible analysis
│   ├── clean_and_analyze.py    #     Clean + model data, answer the 12 business questions
│   ├── extra_analysis.py       #     Experiment, break-even, forecast, write the report
│   └── make_pdfs.py            #     Render markdown reports to PDF (Playwright)
│
├── data/                        # 🗄️  Source data (committed on purpose)
│   ├── orders.csv              #     Orders + refunds + lifecycle status
│   ├── customers.csv           #     Customer master
│   ├── stores.csv              #     Store master (incl. night_enabled flag)
│   ├── riders.csv              #     Rider master
│   ├── experiment_assignment.csv  # Randomised group per customer
│   ├── cost_sheet.json         #     Gross margin, packaging, night store cost
│   └── cost_rider_by_hour.csv  #     Rider cost per IST hour
│
├── outputs/                     # 📦  Generated artifacts (read by the dashboard)
│   ├── delivered_orders.parquet   # The single cleaned analysis table
│   ├── 12_questions.json / .md    # Answers + the SQL that produced them
│   ├── unit_economics.json        # Margin build-up, by hour/city, break-even
│   ├── experiment_readout.json    # SRM, ITT metrics, novelty curve
│   ├── extra_analysis.json        # Experiment table, weekly lift, forecast
│   ├── bonus_analyses.json        # Halo effect + 4-week night forecast
│   ├── weekly_trends.json         # Dashboard-ready aggregates
│   ├── store_breakdown.json       # Per-store, per-window rollups
│   └── data_quality_summary.json  # Every cleaning step, with counts
│
├── docs/                        # 📄  Human-readable deliverables
│   ├── REPORT.md / REPORT.pdf     # Full analytical report
│   └── CFO_MEMO.md / CFO_MEMO.pdf # One-page decision memo
│
└── .streamlit/config.toml       # 🎨  Theme tokens (base colours)
```

<div align="right"><sub><a href="#zippto-night-owl">↑ Back to top</a></sub></div>

---

## 🔐 Environment Variables

All keys are **optional** and only power the Ask-the-Data chatbot. Without one, every other feature works.

| Variable | Required | Used by | Description |
|:--|:--:|:--|:--|
| `GEMINI_API_KEY` | No | AI Analyst | Google AI Studio key. The in-app provider list also supports **xAI Grok** and **Groq** keys entered at runtime. |
| `OPENAI_API_KEY` | No | AI Analyst | OpenAI key (`sk-…`). |

<details>
<summary><b>🔎 How keys are handled (security posture)</b></summary>

<br/>

- Keys entered in the dashboard UI live **only in Streamlit session state** — never written to disk or logs.
- The agent masks the key in any error message before surfacing it (`replace(key, "***")`).
- Generated SQL is restricted to a **single read-only statement** and executed with `enable_external_access=false`.
- No key is required to view the dashboard, run the pipeline, or regenerate reports.

See [ai_agent.py](ai_agent.py) for the exact implementation.

</details>

<div align="right"><sub><a href="#zippto-night-owl">↑ Back to top</a></sub></div>

---

## 📖 API and AI Analyst

There is no multi-tenant REST service — the "API" of this project is its **analysis contract**: the shape of the model table plus the safe SQL execution layer the AI analyst uses.

### Base providers

| Provider | Base URL | Auth header |
|:--|:--|:--|
| Google Gemini | `https://generativelanguage.googleapis.com/v1beta` | `x-goog-api-key` |
| OpenAI | `https://api.openai.com/v1` | `Authorization: Bearer …` |
| xAI Grok | `https://api.x.ai/v1` | `Authorization: Bearer …` |
| Groq | `https://api.groq.com/openai/v1` | `Authorization: Bearer …` |

### Authentication

Bearer-token (or `x-goog-api-key` for Gemini). Model discovery uses `GET /models` (Gemini) or `GET /models` (OpenAI-compatible).

### The data contract — `delivered_orders`

The single table the analyst may query. One row per delivered order, timestamps in **IST**.

| Column | Type | Notes |
|:--|:--|:--|
| `order_id` | TEXT | Unique per order |
| `customer_id` | TEXT | Join key to customers / experiment |
| `store_id` | TEXT | Join key to stores |
| `rider_id` | TEXT | Assigned rider |
| `city` | TEXT | One of `Bengaluru`, `Mumbai`, `Gurugram`, `Hyderabad` |
| `created_at_ist` | TIMESTAMP | Normalised to IST |
| `hour_ist` | INT | 0–23, IST |
| `window_type` | TEXT | `Night` (00:00–03:59) or `Day` |
| `is_since_launch` | BOOLEAN | `true` on/after 2026-09-28 |
| `order_week_ist` | DATE | Week bucket (IST) |
| `launch_week` | INT | 1-based week index since launch |
| `gmv` | DOUBLE | Gross merchandise value |
| `discount` / `delivery_fee` | DOUBLE | Components of net revenue |
| `promised_minutes` / `delivered_minutes` | DOUBLE | Delivery SLA inputs |
| `is_on_time` | BOOLEAN | `delivered_minutes <= promised_minutes` |
| `refunded_gmv` | DOUBLE | Refund attached to the order |
| `net_gmv` | DOUBLE | `gmv - refunded_gmv` |
| `net_revenue` | DOUBLE | `22% * (gmv - discount) + delivery_fee` |
| `rider_cost_per_order` | DOUBLE | From `cost_rider_by_hour` |
| `packaging_cost` | DOUBLE | ₹7 per order |

### Example — ask a question

**Input (user prompt):**

```text
Night orders by city since launch
```

**Model output (JSON):**

```json
{
  "answer": "Night orders since launch, by city.",
  "sql": "SELECT city, COUNT(*) AS night_orders FROM delivered_orders WHERE is_since_launch AND window_type = 'Night' GROUP BY city ORDER BY night_orders DESC;"
}
```

**Executed response (returned to the UI):**

```json
{
  "answer": "Night orders since launch, by city.",
  "sql": "SELECT city, COUNT(*) AS night_orders FROM delivered_orders WHERE is_since_launch AND window_type = 'Night' GROUP BY city ORDER BY night_orders DESC;",
  "tableData": [
    { "city": "Bengaluru", "night_orders": 12312 },
    { "city": "Mumbai",    "night_orders": 7326 },
    { "city": "Hyderabad", "night_orders": 5061 },
    { "city": "Gurugram",  "night_orders": 4644 }
  ]
}
```

> [!NOTE]
> `tableData` is capped at **50 rows**. If the generated SQL is rejected, the response contains `sql_error` instead of a table — the app renders it as an error banner without crashing.

<div align="right"><sub><a href="#zippto-night-owl">↑ Back to top</a></sub></div>

---

## 🧪 Testing and Data Quality

This project treats **data quality as a test suite**. The pipeline logs every correction, and correctness is verified by invariants plus an independent recomputation.

### Cleaning funnel (340,249 → 316,981)

| Step | Rows | What happened |
|:--|--:|:--|
| Raw rows loaded | 340,249 | `orders.csv` |
| − Duplicates removed | −3,702 | one row kept per `order_id` |
| − Test orders dropped | −900 | `is_test` or `C_TEST_QA` |
| − Cancelled excluded | −8,661 | `status = CANCELLED` |
| **Delivered orders** | **316,981** | final analysis table |

Corrections applied: **102,224** legacy `legacy_pos` timestamps converted UTC → IST (+05:30, once), **102,359** city strings mapped across **13 spellings → 4 canonical cities**, and **10,005** refund rows attached to their original order.

### Run the verifier

```bash
# Re-derive every correction and print the counts
python pipeline/clean_and_analyze.py
cat outputs/data_quality_summary.json
```

### Invariants that must hold

```python
import pandas as pd

df = pd.read_parquet("outputs/delivered_orders.parquet")

# 1. No night orders before launch (night shipped in week 9 of the data)
assert not (df.is_since_launch & (df.window_type == "Night") & (df.launch_week < 1)).any()

# 2. Night window is exactly 00:00–03:59 IST
assert df.loc[df.window_type == "Night", "hour_ist"].between(0, 3).all()
assert df.loc[df.window_type == "Day", "hour_ist"].notna().all()

# 3. One row per order, only delivered orders survive
assert df.order_id.is_unique
assert (df.net_gmv <= df.gmv).all()
```

### Cross-checks

- ✅ The **12 business questions** are recomputed independently in pandas against the DuckDB results.
- ✅ Sample-ratio mismatch (SRM) and pre-launch balance are tested before any experiment result is read.
- ✅ The dashboard's margin includes the night store cost (a bug that once made nights look profitable).
- ✅ Manual QA of every page, the night theme, and the AI connection is documented in `docs/REPORT.md` (§M7).

<div align="right"><sub><a href="#zippto-night-owl">↑ Back to top</a></sub></div>

---

## 🚀 Deployment

The app deploys as-is on **Streamlit Community Cloud** — the same setup that powers the [live demo](https://zippto-night-delivery-service.streamlit.app/).

### Deploy in a few steps

1. Push the repository to GitHub.
2. Go to <https://share.streamlit.io> and click **New app**.
3. Choose the repo, branch `main`, and main file `streamlit_app.py`.
4. *(Optional)* Under **Advanced settings → Secrets**, add your AI key:

   ```toml
   GEMINI_API_KEY = "your_key"
   OPENAI_API_KEY = "your_key"
   ```

5. Click **Deploy** — Streamlit builds and hosts it automatically.

> [!IMPORTANT]
> Keep `data/` and `outputs/` committed: the dashboard reads those files at runtime. Re-run the pipeline and push whenever the data changes.

<div align="right"><sub><a href="#zippto-night-owl">↑ Back to top</a></sub></div>

---

## 🤝 Contributing

Contributions, fixes, and new analyses are welcome.

### Branch naming

```text
feat/<short-description>     # new analysis or dashboard page
fix/<short-description>      # bug fix
docs/<short-description>     # documentation only
chore/<short-description>    # tooling, deps, refactors
data/<short-description>     # data-quality or pipeline changes
```

### Commit convention *(Conventional Commits)*

```text
feat(experiment): add CUPED variance reduction
fix(timestamps): convert legacy_pos UTC rows once
docs(readme): add architecture diagrams
```

### Pull request process

1. Fork the repo and branch from `main`.
2. Keep changes focused; re-run `clean_and_analyze.py` and `extra_analysis.py` if you touch the pipeline.
3. Ensure the [invariants](#-testing-and-data-quality) still hold and update `docs/REPORT.md` if the numbers change.
4. Open a PR describing **what** changed and **why**, and attach before/after figures for chart changes.

> [!TIP]
> Reproducibility first: any change to the pipeline must keep the outputs deterministic, and any new metric must ship with the SQL that produced it.

<div align="right"><sub><a href="#zippto-night-owl">↑ Back to top</a></sub></div>

---

## ❓ FAQ

<details>
<summary><b>Is this real production data?</b></summary>

<br/>

The repository ships an anonymised, analysis-ready dataset for the case study. The methodology — cleaning, unit economics, experiment design, and reporting — mirrors a real production workflow and is fully reproducible from the committed files.

</details>

<details>
<summary><b>Why does night delivery lose money if demand and repeat rates are high?</b></summary>

<br/>

Three reasons: a lower average order value (₹475 at night vs ₹575 by day), a higher rider cost per order (₹58 vs ₹35, since night hours cost more), and the fixed **₹2,300 per store per night** overhead spread across too few orders. Demand alone doesn't cover the fixed cost — you need ~48 night orders per store-night to break even after refunds.

</details>

<details>
<summary><b>Do I need an API key to run this?</b></summary>

<br/>

No. Everything except the **Ask the Data** chatbot works without any key. Add `GEMINI_API_KEY` or `OPENAI_API_KEY` only if you want the natural-language SQL analyst.

</details>

<details>
<summary><b>Which providers does the AI analyst support?</b></summary>

<br/>

Google Gemini, OpenAI, xAI Grok, and Groq — selectable in the UI, with the model list fetched live from your key so it never goes stale.

</details>

<details>
<summary><b>Can I host it myself?</b></summary>

<br/>

Yes — deploy it free on **Streamlit Community Cloud**. See [Deployment](#-deployment).

</details>

<details>
<summary><b>What Python version do I need?</b></summary>

<br/>

Python **3.11+**, tested on **3.13**.

</details>

<div align="right"><sub><a href="#zippto-night-owl">↑ Back to top</a></sub></div>

---

## 🔎 The 12 Business Questions

<details>
<summary><b>Expand the full answer table (with headline results)</b></summary>

<br/>

| # | Question | Answer |
|:--:|:--|:--|
| 1 | Delivered orders after cleaning | **316,981** |
| 2 | Net GMV by city since launch | Bengaluru ₹32.12 Cr · Mumbai ₹29.16 Cr · Gurugram ₹17.02 Cr · Hyderabad ₹16.82 Cr |
| 3 | Night share of orders since launch | **16.89%** |
| 4 | Average order value | Day ₹575.30 · Night ₹475.08 |
| 5 | On-time % | Day 66.58% · Night 80.31% |
| 6 | Contribution margin / order | Day ₹97.17 · Night **−₹21.52** (after refunds −₹34.44) |
| 7 | Worst city by night margin / order | **Hyderabad (−₹52.14)** |
| 8 | Night repeat rate | **85.72%** |
| 9 | Refund rate | Day 1.81% · Night 2.72% |
| 10 | Duplicate rows removed | 3,702 |
| 11 | Raw UTC-timestamped rows | 102,224 |
| 12 | Experiment lift (free delivery vs control) | Free 0.7467 · Control 0.6501 · **+14.85%** |

Every answer ships with the exact SQL that produced it in [`outputs/12_questions.md`](outputs/12_questions.md).

</details>

<div align="right"><sub><a href="#zippto-night-owl">↑ Back to top</a></sub></div>

---

<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:4C1D95,55:FF3269,100:FDE047&height=150&section=footer&text=Built%20for%20decision-makers%20who%20trust%20the%20numbers&fontSize=20&fontColor=ffffff&fontAlignY=72" width="100%" alt="footer" />

**Zippto Night Owl** · Built by [Girish Indurkar](https://github.com/girish-indurkar)

<a href="https://zippto-night-delivery-service.streamlit.app/"><img src="https://img.shields.io/badge/Live_Demo-FF4B4B?style=flat-square&logo=streamlit&logoColor=white" alt="Live" /></a>
<a href="https://github.com/girish-indurkar/Zippto"><img src="https://img.shields.io/badge/Source-181717?style=flat-square&logo=github&logoColor=white" alt="Source" /></a>
<a href="docs/REPORT.md"><img src="https://img.shields.io/badge/Full_Report-4C1D95?style=flat-square" alt="Report" /></a>

<sub><a href="#zippto-night-owl">↑ Back to top</a></sub>

</div>
