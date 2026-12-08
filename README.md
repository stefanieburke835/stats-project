# BUS 310 RideShare Final Project

**Author:** James Labadorf

**Business question:** Do weekday and weekend ride requests, fares, and cancellations differ for Metro Mobility, and how might summary-level demand assumptions affect estimated operations and revenue?  
**Segment:** All 20,000 Metro Mobility ride requests recorded in `rideshare.db`, with completed-trip-only fare analysis.  
**Interactive website:** Open [site/index.html](./site/index.html) locally or publish it with GitHub Pages.  
**Python dashboard:** Run locally with `streamlit run app.py`.

## Publish the interactive website with GitHub Pages

The static website is in `site/`; it does not need Python or the RideShare database to run.
The GitHub Actions workflow at `.github/workflows/pages.yml` publishes only this folder, so the
database, row-level data, and analysis files are not included in the website artifact.

1. Push this project to a GitHub repository on the `main` branch.
2. In the repository, open **Settings → Pages** and set the build/deployment source to **GitHub Actions**.
3. The workflow deploys on each push to `main`. Find the website URL under **Settings → Pages** or in the completed workflow.

The dashboard uses aggregated findings from the project. Its what-if controls recalculate estimates in the browser; they do not alter the actual results or rerun statistical tests.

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
3. Before analysis, run `queries/baseline_reproduction.sql` against the course RideShare database
   in read-only mode. It verifies the completed-trip count, mean fare, and sample standard deviation.
4. Run the other saved SQL queries in `queries/` against the read-only database.
5. Run the analysis scripts in `analysis/` in order to reproduce your tests, models, and `data/` outputs.
6. Launch the dashboard:
   ```bash
   streamlit run app.py
   ```

## Project layout

- `queries/` — every SQL query you relied on (one `.sql` file each)
- `analysis/` — Python scripts for statistical tests and models
- `data/` — small result files read by the dashboard
- `app.py` — Streamlit dashboard
- `site/` — GitHub Pages-ready interactive website
- `.github/workflows/pages.yml` — automated GitHub Pages deployment
- `AGENTS.md` — standing instructions for your AI coding tool
- `AI_DISCLOSURE.md` — AI tool used, prompt summary, and AI-built parts