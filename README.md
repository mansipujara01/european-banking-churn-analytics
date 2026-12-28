# Customer Segmentation & Churn Pattern Analytics in European Banking

Segmentation-driven retail banking churn analytics across France, Germany, and Spain (`FY 2025`, `n = 10,000` customer accounts, `€764.86M` total deposits).

## Project Structure

- `data/European_Bank.csv` — Source dataset (10,000 rows, 14 columns; constant `Year = 2025`, `Surname` removed prior to modeling).
- `analytics.py` — Shared data validation, segmentation engineering, KPI engine, and statistical tests (Chi-square, Cramér's V, Welch's t-test).
- `run_full_analysis.py` — Reproducible batch script generating `outputs/analysis_summary.json` and `outputs/european_bank_segmented.csv`.
- `app.py` — Interactive Streamlit web application with 5 analytical modules, dynamic sidebar filters, KPI strip, interactive Altair charts, revenue-risk simulator, and customer drill-down export.
- `deliverables/Research_Paper_European_Banking_Churn.md` — Complete research paper (EDA, statistical insights, risk personas, strategic recommendations).
- `deliverables/Executive_Summary_Government_Stakeholders.md` — Policy-oriented executive summary for government and supervisory stakeholders.

## Key Portfolio KPIs

| KPI | Value |
| --- | --- |
| Overall Churn Rate | **20.37%** (2,037 / 10,000) |
| High-Value Churn Ratio (>€120k) | **1.18×** (24.05% churn) |
| Peak Geographic Risk Index | **159.3** (Germany: 32.44% churn) |
| Engagement Drop Indicator | **+12.58 pp** (Inactive 26.85% vs. Active 14.27%, 1.88×) |
| Deposit Balance at Risk | **€185.59M** (24.26% of €764.86M total deposits) |

## Quick Start

```powershell
pip install -r requirements.txt
python run_full_analysis.py
streamlit run app.py
```
