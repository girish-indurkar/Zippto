# Zippto Night Owl

Live dashboard: ADD LINK
Report: [docs/REPORT.md](docs/REPORT.md). CFO memo: [docs/CFO_MEMO.md](docs/CFO_MEMO.md).

## Run
    pip install -r requirements.txt
    python pipeline/clean_and_analyze.py
    python pipeline/extra_analysis.py
    streamlit run streamlit_app.py

Commit `data/` and `outputs/`: the dashboard reads them.
