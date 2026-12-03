# BUS 310 RideShare Final Project

**Author:** James Labadorf

**Business question:** Do weekday and weekend ride requests, fares, and cancellations differ for Metro Mobility, and how might summary-level demand assumptions affect estimated operations and revenue?  
**Segment:** All 20,000 Metro Mobility ride requests recorded in `rideshare.db`, with completed-trip-only fare analysis.  
**Live dashboard:** Run locally with `streamlit run app.py`

## How to re-run this project

1. Create and activate a Python 3.12 virtual environment:
   ```bash
   python -m venv .venv
   # Windows PowerShell: .venv\Scripts\Activate.ps1
   # Mac / Linux:        source .venv/bin/activate
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the saved SQL queries in `queries/` against the course RideShare database (read-only).
4. Run the analysis scripts in `analysis/` in order to reproduce your tests, models, and `data/` outputs.
5. Launch the dashboard:
   ```bash
   streamlit run app.py
   ```

## Project layout

- `queries/` — every SQL query you relied on (one `.sql` file each)
- `analysis/` — Python scripts for statistical tests and models
- `data/` — small result files read by the dashboard
- `app.py` — Streamlit dashboard
- `AGENTS.md` — standing instructions for your AI coding tool
- `AI_DISCLOSURE.md` — AI tool used, prompt summary, and AI-built parts