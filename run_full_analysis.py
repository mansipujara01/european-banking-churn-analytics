"""Run complete EDA, hypothesis testing, segmentation, and high-value analysis."""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from analytics import (
    AGE_ORDER,
    BALANCE_ORDER,
    CREDIT_ORDER,
    GENDER_ORDER,
    GEO_ORDER,
    PRODUCT_ORDER,
    SALARY_ORDER,
    TENURE_ORDER,
    chi2_independence_pvalue,
    compute_kpis,
    load_and_prepare_data,
    segment_summary,
    welch_ttest,
)

OUT_DIR = Path(__file__).resolve().parent / "outputs"
OUT_DIR.mkdir(parents=True, exist_ok=True)

df, validation = load_and_prepare_data()
kpis = compute_kpis(df, high_balance_threshold=120000.0)

results = {
    "validation": validation,
    "kpis": kpis,
    "segments": {},
    "interactions": {},
    "statistical_tests": {},
    "high_value_sensitivity": {},
    "profile_comparison": {},
}

# Save processed dataset for reference
df.to_csv(OUT_DIR / "european_bank_segmented.csv", index=False)

# Segment tables
segment_specs = [
    ("Geography", GEO_ORDER),
    ("AgeGroup", AGE_ORDER),
    ("CreditScoreBand", CREDIT_ORDER),
    ("TenureGroup", TENURE_ORDER),
    ("BalanceSegment", BALANCE_ORDER),
    ("SalaryBand", SALARY_ORDER),
    ("Gender", GENDER_ORDER),
    ("EngagementStatus", ["Inactive", "Active"]),
    ("CreditCardStatus", ["No Credit Card", "Has Credit Card"]),
    ("ProductTier", PRODUCT_ORDER),
    ("StabilityTier", ["Lower Stability", "Moderate Stability", "High Stability"]),
]

for col, order in segment_specs:
    tbl = segment_summary(df, col, order)
    results["segments"][col] = tbl.to_dict(orient="records")
    print(f"\n=== SEGMENT: {col} ===")
    print(
        tbl[[col, "Customers", "Churned", "ChurnRatePct", "CustomerSharePct", "ChurnContributionPct", "RiskIndex", "ChurnedBalance", "ChurnedBalanceSharePct"]]
        .round(2)
        .to_string(index=False)
    )

# Exact Tenure year-by-year
ten_yr = segment_summary(df, "Tenure")
results["segments"]["TenureYear"] = ten_yr.to_dict(orient="records")
print("\n=== TENURE BY YEAR ===")
print(ten_yr[["Tenure", "Customers", "Churned", "ChurnRatePct", "RiskIndex"]].round(2).to_string(index=False))

# Churned vs Retained continuous profile comparison
print("\n=== CHURNED VS RETAINED PROFILE ===")
for col in ["CreditScore", "Age", "Tenure", "Balance", "NumOfProducts", "EstimatedSalary", "FinancialStabilityScore"]:
    a = df.loc[df["Exited"] == 1, col].to_numpy(dtype=float)
    b = df.loc[df["Exited"] == 0, col].to_numpy(dtype=float)
    tt = welch_ttest(a, b)
    tt["median_churned"] = round(float(np.median(a)), 2)
    tt["median_retained"] = round(float(np.median(b)), 2)
    results["profile_comparison"][col] = tt
    print(f"{col}: churned={tt['mean_churned']} (med {tt['median_churned']}), retained={tt['mean_retained']} (med {tt['median_retained']}), diff={tt['diff']}, t={tt['t_stat']}, p={tt['p_value']:.2e}")

# Chi-square tests of independence
print("\n=== CHI-SQUARE TESTS (Cramer's V) ===")
for col in ["Geography", "Gender", "AgeGroup", "CreditScoreBand", "TenureGroup", "BalanceSegment", "SalaryBand", "NumOfProducts", "IsActiveMember", "HasCrCard", "StabilityTier"]:
    res = chi2_independence_pvalue(df, col)
    results["statistical_tests"][col] = res
    print(f"{col:18s}: chi2={res['chi2']:10.3f}, dof={res['dof']}, V={res['cramers_v']:.4f}, p={res['p_value']:.2e}")

# Interactions: Geography x AgeGroup
ga = (
    df.groupby(["Geography", "AgeGroup"], observed=True)
    .agg(Customers=("CustomerId", "count"), Churned=("Exited", "sum"), ChurnRatePct=("Exited", lambda s: s.mean() * 100), ChurnedBalance=("Balance", lambda s: float(s[df.loc[s.index, "Exited"] == 1].sum())))
    .reset_index()
)
results["interactions"]["Geography_AgeGroup"] = ga.to_dict(orient="records")
print("\n=== GEOGRAPHY x AGE GROUP (Churn %) ===")
print(ga.pivot(index="Geography", columns="AgeGroup", values="ChurnRatePct").round(2).to_string())

# Geography x Gender
gg = (
    df.groupby(["Geography", "Gender"], observed=True)
    .agg(Customers=("CustomerId", "count"), Churned=("Exited", "sum"), ChurnRatePct=("Exited", lambda s: s.mean() * 100), AvgBalance=("Balance", "mean"))
    .reset_index()
)
results["interactions"]["Geography_Gender"] = gg.to_dict(orient="records")
print("\n=== GEOGRAPHY x GENDER (Churn %) ===")
print(gg.pivot(index="Geography", columns="Gender", values="ChurnRatePct").round(2).to_string())

# Geography x BalanceSegment
gb = (
    df.groupby(["Geography", "BalanceSegment"], observed=True)
    .agg(Customers=("CustomerId", "count"), Churned=("Exited", "sum"), ChurnRatePct=("Exited", lambda s: s.mean() * 100), ChurnedBalance=("Balance", lambda s: float(s[df.loc[s.index, "Exited"] == 1].sum())))
    .reset_index()
)
results["interactions"]["Geography_BalanceSegment"] = gb.to_dict(orient="records")
print("\n=== GEOGRAPHY x BALANCE SEGMENT (Customers & Churn %) ===")
print(gb.round(2).to_string(index=False))

# Geography x EngagementStatus
ge = (
    df.groupby(["Geography", "EngagementStatus"], observed=True)
    .agg(Customers=("CustomerId", "count"), Churned=("Exited", "sum"), ChurnRatePct=("Exited", lambda s: s.mean() * 100))
    .reset_index()
)
results["interactions"]["Geography_Engagement"] = ge.to_dict(orient="records")
print("\n=== GEOGRAPHY x ENGAGEMENT (Churn %) ===")
print(ge.pivot(index="Geography", columns="EngagementStatus", values="ChurnRatePct").round(2).to_string())

# Geography x ProductTier
gp = (
    df.groupby(["Geography", "ProductTier"], observed=True)
    .agg(Customers=("CustomerId", "count"), Churned=("Exited", "sum"), ChurnRatePct=("Exited", lambda s: s.mean() * 100))
    .reset_index()
)
results["interactions"]["Geography_ProductTier"] = gp.to_dict(orient="records")
print("\n=== GEOGRAPHY x PRODUCT TIER (Churn %) ===")
print(gp.pivot(index="Geography", columns="ProductTier", values="ChurnRatePct").round(2).to_string())

# Balance x Salary cross-tab
bs = (
    df.groupby(["BalanceSegment", "SalaryBand"], observed=True)
    .agg(Customers=("CustomerId", "count"), Churned=("Exited", "sum"), ChurnRatePct=("Exited", lambda s: s.mean() * 100), ChurnedBalance=("Balance", lambda s: float(s[df.loc[s.index, "Exited"] == 1].sum())))
    .reset_index()
)
results["interactions"]["Balance_Salary"] = bs.to_dict(orient="records")
print("\n=== BALANCE x SALARY (Churn %) ===")
print(bs.pivot(index="BalanceSegment", columns="SalaryBand", values="ChurnRatePct").round(2).to_string())

# High-value sensitivity across thresholds
print("\n=== HIGH-VALUE SENSITIVITY ===")
for label, thresh in [("Balance > €100k", 100000), ("Balance > €120k (Primary)", 120000), ("Top Quartile (≥ €127.6k)", float(df["Balance"].quantile(0.75)) - 0.01), ("Balance > €150k", 150000)]:
    sub = df[df["Balance"] > thresh]
    ch = int(sub["Exited"].sum())
    bal = float(sub["Balance"].sum())
    ch_bal = float(sub.loc[sub["Exited"] == 1, "Balance"].sum())
    rec = {
        "threshold": label,
        "customers": int(len(sub)),
        "churned": ch,
        "churn_rate_pct": round(float(sub["Exited"].mean() * 100), 2),
        "ratio_to_overall": round(float(sub["Exited"].mean() / df["Exited"].mean()), 2),
        "churned_balance": round(ch_bal, 2),
        "share_of_total_churned_balance_pct": round(ch_bal / float(df.loc[df["Exited"] == 1, "Balance"].sum()) * 100, 2),
    }
    results["high_value_sensitivity"][label] = rec
    print(f"{label:28s}: n={rec['customers']:4d}, churn={rec['churned']:4d} ({rec['churn_rate_pct']:5.2f}%, {rec['ratio_to_overall']:.2f}x), churned_bal=€{rec['churned_balance']/1e6:.2f}M ({rec['share_of_total_churned_balance_pct']:.1f}% of churned deposits)")

# Risk personas
rp = segment_summary(df, "RiskPersona").sort_values("ChurnRatePct", ascending=False)
results["segments"]["RiskPersona"] = rp.to_dict(orient="records")
print("\n=== RISK PERSONAS ===")
print(rp[["RiskPersona", "Customers", "Churned", "ChurnRatePct", "ChurnContributionPct", "ChurnedBalance"]].round(2).to_string(index=False))

# Top-tier joint check: German + Female + Age 46-60 + Inactive
top_pocket = df[(df["Geography"] == "Germany") & (df["Age"] >= 46) & (df["Age"] <= 60) & (df["IsActiveMember"] == 0)]
print(f"\nGerman 46-60 Inactive: n={len(top_pocket)}, churn={int(top_pocket['Exited'].sum())} ({top_pocket['Exited'].mean()*100:.2f}%), churned_bal=€{top_pocket.loc[top_pocket['Exited']==1,'Balance'].sum()/1e6:.2f}M")

# Zero-balance by geography
print("\n=== ZERO BALANCE SHARE BY GEOGRAPHY ===")
print(df.groupby("Geography")["Balance"].apply(lambda s: (s == 0).mean() * 100).round(2).to_string())

# Product x Balance mean
print("\n=== NUM OF PRODUCTS x BALANCE ===")
print(df.groupby("NumOfProducts").agg(n=("CustomerId", "count"), churn_pct=("Exited", lambda s: s.mean()*100), zero_bal_pct=("Balance", lambda s: (s==0).mean()*100), avg_bal=("Balance", "mean")).round(2).to_string())

with open(OUT_DIR / "analysis_summary.json", "w", encoding="utf-8") as f:
    json.dump(results, f, indent=2, default=str)

print("\n=== KPIs SUMMARY ===")
print(json.dumps(kpis, indent=2))
print("\nSaved analysis_summary.json and european_bank_segmented.csv")
