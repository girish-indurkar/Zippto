# Zippto Night Owl — Python & Streamlit BI Dashboard

Complete, reproducible data engineering pipeline (DuckDB + Python `.venv`) and Power BI–style Streamlit dashboard for the **Zippto Night Owl** (00:00–04:00 IST) strategic decision.

## 1. Setup & Data Pipeline (`.venv`)
```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install duckdb pandas scipy statsmodels pyarrow streamlit plotly
.\.venv\Scripts\python.exe .\pipeline\clean_and_analyze.py
```
Outputs are written to `outputs/`.

## 2. Run Streamlit Dashboard
```powershell
.\.venv\Scripts\streamlit.exe run .\streamlit_app.py
```
Open `http://localhost:8501`.

## 3. AI SQL Analyst (`ai_agent.py`)
Supports **Google Gemini**, **OpenAI**, **xAI Grok**, and **Groq** API keys entered directly in the **Ask the Data** tab (kept in session only).
