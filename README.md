# Customer Segmentation & Churn Pattern Analytics in European Banking

[![Live Streamlit App](https://img.shields.io/badge/Live_Dashboard-Streamlit_Cloud-FF4B4B?logo=streamlit&logoColor=white)](https://european-banking-churn-analytics-wktp28x4mwwq3ateberchw.streamlit.app/)

Segmentation-driven retail banking churn analytics across **France, Germany, and Spain** (`FY 2025`, `n = 10,000` customer accounts, `€764.86M` total deposits).

> **Live Dashboard:** [european-banking-churn-analytics.streamlit.app](https://european-banking-churn-analytics-wktp28x4mwwq3ateberchw.streamlit.app/)

## Deliverables

| Deliverable | File | Description |
| --- | --- | --- |
| **Live Web Dashboard** | [Open Streamlit App](https://european-banking-churn-analytics-wktp28x4mwwq3ateberchw.streamlit.app/) (`app.py`) | 5-tab interactive analytics app with dynamic filters, KPIs, revenue-risk simulator & CSV export |
| **Research Paper (Word)** | [deliverables/Research_Paper_European_Banking_Churn.docx](deliverables/Research_Paper_European_Banking_Churn.docx) | Formatted research paper covering EDA, statistical tests, risk personas & recommendations |
| **Research Paper (Markdown)** | [deliverables/Research_Paper_European_Banking_Churn.md](deliverables/Research_Paper_European_Banking_Churn.md) | Source Markdown version of the research paper |
| **Executive Summary** | [deliverables/Executive_Summary_Government_Stakeholders.md](deliverables/Executive_Summary_Government_Stakeholders.md) | Policy-grade summary tailored for government and supervisory stakeholders |
| **Executive Slide Deck** | [deliverables/European_Banking_Churn_Deck.pptx](deliverables/European_Banking_Churn_Deck.pptx) | 12-slide widescreen PowerPoint deck with native editable charts |
| **Explanation Video** | [deliverables/European_Banking_Churn_Explanation_Video.mp4](deliverables/European_Banking_Churn_Explanation_Video.mp4) | Narrated 1080p walkthrough video (`7m 56s`) covering all 12 slides |

## Key Portfolio KPIs

| KPI | Value |
| --- | --- |
| Overall Churn Rate | **20.37%** (`2,037 / 10,000`) |
| High-Value Churn Ratio (`>€120k`) | **1.18×** (`24.05%` churn; `€110.08M` lost) |
| Peak Geographic Risk Index (`100` = avg) | **159.3** (Germany: `32.44%` churn) |
| Engagement Drop Indicator | **+12.58 pp** (Inactive `26.85%` vs. Active `14.27%`, `1.88×`) |
| Deposit Balance at Risk | **€185.59M** (`24.26%` of `€764.86M` total deposits) |

## Repository Structure

- `app.py` — Interactive Streamlit dashboard (`5` tabs, dynamic sidebar filters, Altair visuals).
- `analytics.py` — Shared data validation, segmentation engine, KPI formulas, and statistical tests (Chi-square, Cramér's V, Welch's t-test).
- `run_full_analysis.py` — Reproducible batch script generating `outputs/analysis_summary.json` and `outputs/european_bank_segmented.csv`.
- `eda_profile.py` — Initial data profiling script (relative path, portable).
- `data/European_Bank.csv` — Source dataset (`10,000` rows, `14` columns; constant `Year = 2025`, `Surname` dropped prior to modeling).
- `.streamlit/config.toml` — Corporate banking theme configuration for Streamlit.
- `requirements.txt` — Minimal Python dependencies (`streamlit`, `pandas`, `numpy`, `altair`).
- `deliverables/` — Complete submission suite (research papers, executive summary, slide deck, walkthrough video).

## Key Insights

- **Top drivers (Cramér's V):** Product count (`0.3878`), age group (`0.3509`), geography (`0.1736`), activity status (`0.1561`), balance segment (`0.1224`), and gender (`0.1065`). Credit score (`p = 0.075`), tenure (`p = 0.253`), salary (`p = 0.470`), and credit card ownership (`p = 0.475`) are not significant standalone drivers.
- **German zero-balance confounder:** France (`48.22%`) and Spain (`48.41%`) hold large shares of `€0` accounts versus `0.00%` in Germany—yet Germany still churns **1.6–2.0×** higher strictly within funded accounts (`31.38%–33.49%`).
- **Actionable risk concentration:** Just 3 priority personas (`3–4` product anomalies, German inactive `46+`, and non-German inactive `46+`) represent **11.3%** of customers yet drive **40.3%** of all churn and **€73.20M** in lost deposits.

## Run Locally

```powershell
pip install -r requirements.txt
python run_full_analysis.py
streamlit run app.py
```
