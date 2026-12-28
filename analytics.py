"""Shared data validation, segmentation, and KPI engine for European Banking Churn Analytics."""

from __future__ import annotations

import math
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

DATA_PATH = Path(__file__).resolve().parent / "data" / "European_Bank.csv"

AGE_ORDER = ["<30", "30–45", "46–60", "60+"]
CREDIT_ORDER = ["Low (<600)", "Medium (600–700)", "High (>700)"]
TENURE_ORDER = ["New (0–2 yrs)", "Mid-term (3–6 yrs)", "Long-term (7–10 yrs)"]
BALANCE_ORDER = ["Zero-balance (€0)", "Low-balance (€1–€120k)", "High-balance (>€120k)"]
SALARY_ORDER = ["Low (<€50k)", "Lower-Mid (€50k–€100k)", "Upper-Mid (€100k–€150k)", "High (>€150k)"]
GEO_ORDER = ["Germany", "France", "Spain"]
GENDER_ORDER = ["Female", "Male"]
PRODUCT_ORDER = ["1 Product", "2 Products", "3 Products", "4 Products"]


def validate_raw_data(df: pd.DataFrame) -> dict[str, Any]:
    """Validate schema, binary fields, product range, duplicates, and null values."""
    expected_cols = [
        "Year",
        "CustomerId",
        "Surname",
        "CreditScore",
        "Geography",
        "Gender",
        "Age",
        "Tenure",
        "Balance",
        "NumOfProducts",
        "HasCrCard",
        "IsActiveMember",
        "EstimatedSalary",
        "Exited",
    ]
    missing_cols = [c for c in expected_cols if c not in df.columns]
    null_counts = {k: int(v) for k, v in df.isnull().sum().items()}
    binary_checks = {
        col: {
            "unique_values": sorted(int(v) for v in df[col].dropna().unique()),
            "is_valid_binary": set(df[col].dropna().unique()).issubset({0, 1}),
        }
        for col in ["HasCrCard", "IsActiveMember", "Exited"]
    }
    product_values = sorted(int(v) for v in df["NumOfProducts"].dropna().unique())
    return {
        "row_count": int(len(df)),
        "column_count": int(len(df.columns)),
        "missing_columns": missing_cols,
        "total_nulls": int(df.isnull().sum().sum()),
        "null_counts": null_counts,
        "exact_duplicates": int(df.duplicated().sum()),
        "duplicate_customer_ids": int(df["CustomerId"].duplicated().sum()),
        "years": sorted(int(v) for v in df["Year"].unique()) if "Year" in df.columns else [],
        "geographies": sorted(df["Geography"].unique().tolist()),
        "genders": sorted(df["Gender"].unique().tolist()),
        "binary_checks": binary_checks,
        "product_values": product_values,
        "products_valid": all(1 <= v <= 4 for v in product_values),
        "age_range": [int(df["Age"].min()), int(df["Age"].max())],
        "credit_score_range": [int(df["CreditScore"].min()), int(df["CreditScore"].max())],
        "tenure_range": [int(df["Tenure"].min()), int(df["Tenure"].max())],
        "balance_range": [float(df["Balance"].min()), float(df["Balance"].max())],
        "salary_range": [float(df["EstimatedSalary"].min()), float(df["EstimatedSalary"].max())],
        "zero_balance_count": int((df["Balance"] == 0).sum()),
        "zero_balance_pct": float((df["Balance"] == 0).mean() * 100),
    }


def load_and_prepare_data(path: Path | str = DATA_PATH) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Load CSV, validate integrity, drop Surname, and engineer analytical segments."""
    raw_df = pd.read_csv(path)
    validation = validate_raw_data(raw_df)

    # Drop non-analytical PII field (Surname). Year is constant (2025) and retained in validation metadata.
    df = raw_df.drop(columns=["Surname"]).copy()

    # Standardized string labels
    df["Geography"] = df["Geography"].astype(str).str.strip()
    df["Gender"] = df["Gender"].astype(str).str.strip()
    df["ChurnLabel"] = np.where(df["Exited"] == 1, "Churned", "Retained")
    df["EngagementStatus"] = np.where(df["IsActiveMember"] == 1, "Active", "Inactive")
    df["CreditCardStatus"] = np.where(df["HasCrCard"] == 1, "Has Credit Card", "No Credit Card")

    # Age Segmentation: <30, 30–45, 46–60, 60+
    df["AgeGroup"] = pd.Categorical(
        pd.cut(
            df["Age"],
            bins=[0, 29, 45, 60, 120],
            labels=AGE_ORDER,
            include_lowest=True,
        ),
        categories=AGE_ORDER,
        ordered=True,
    )

    # Credit Score Bands: Low (<600), Medium (600–700), High (>700)
    df["CreditScoreBand"] = pd.Categorical(
        pd.cut(
            df["CreditScore"],
            bins=[0, 599, 700, 1000],
            labels=CREDIT_ORDER,
            include_lowest=True,
        ),
        categories=CREDIT_ORDER,
        ordered=True,
    )

    # Tenure Groups: New (0–2), Mid-term (3–6), Long-term (7–10)
    df["TenureGroup"] = pd.Categorical(
        pd.cut(
            df["Tenure"],
            bins=[-1, 2, 6, 15],
            labels=TENURE_ORDER,
            include_lowest=True,
        ),
        categories=TENURE_ORDER,
        ordered=True,
    )

    # Balance Segments: Zero-balance (€0), Low-balance (€1–€120k), High-balance (>€120k)
    df["BalanceSegment"] = pd.Categorical(
        np.select(
            [df["Balance"] == 0, df["Balance"] <= 120000, df["Balance"] > 120000],
            BALANCE_ORDER,
            default=BALANCE_ORDER[1],
        ),
        categories=BALANCE_ORDER,
        ordered=True,
    )

    # Salary Bands
    df["SalaryBand"] = pd.Categorical(
        pd.cut(
            df["EstimatedSalary"],
            bins=[-1, 50000, 100000, 150000, 250000],
            labels=SALARY_ORDER,
            include_lowest=True,
        ),
        categories=SALARY_ORDER,
        ordered=True,
    )

    # Product Tier
    df["ProductTier"] = pd.Categorical(
        df["NumOfProducts"].map(
            {1: "1 Product", 2: "2 Products", 3: "3 Products", 4: "4 Products"}
        ),
        categories=PRODUCT_ORDER,
        ordered=True,
    )

    # Derived financial ratios & stability score (0–100 scale, min-max weighted)
    cs_norm = (df["CreditScore"] - df["CreditScore"].min()) / (df["CreditScore"].max() - df["CreditScore"].min())
    bal_norm = (df["Balance"] - df["Balance"].min()) / (df["Balance"].max() - df["Balance"].min())
    sal_norm = (df["EstimatedSalary"] - df["EstimatedSalary"].min()) / (df["EstimatedSalary"].max() - df["EstimatedSalary"].min())
    ten_norm = (df["Tenure"] - df["Tenure"].min()) / (df["Tenure"].max() - df["Tenure"].min())
    df["FinancialStabilityScore"] = np.round(
        (0.35 * cs_norm + 0.30 * bal_norm + 0.20 * sal_norm + 0.15 * ten_norm) * 100, 1
    )
    df["StabilityTier"] = pd.Categorical(
        pd.qcut(df["FinancialStabilityScore"], q=3, labels=["Lower Stability", "Moderate Stability", "High Stability"]),
        categories=["Lower Stability", "Moderate Stability", "High Stability"],
        ordered=True,
    )

    df["BalanceToSalaryRatio"] = np.where(
        df["EstimatedSalary"] > 0, df["Balance"] / df["EstimatedSalary"], 0.0
    )
    df["IsHighBalance"] = (df["Balance"] > 120000).astype(int)
    df["IsTopQuartileBalance"] = (df["Balance"] >= df["Balance"].quantile(0.75)).astype(int)
    df["IsHighSalary"] = (df["EstimatedSalary"] >= 150000).astype(int)

    # High-value flag: Balance > €120k (standard High-balance segment)
    df["IsHighValue"] = (df["Balance"] > 120000).astype(int)
    df["RiskPersona"] = np.select(
        [
            (df["NumOfProducts"] >= 3),
            (df["Geography"] == "Germany") & (df["Age"] >= 46) & (df["IsActiveMember"] == 0),
            (df["Age"] >= 46) & (df["IsActiveMember"] == 0),
            (df["Balance"] > 120000) & (df["IsActiveMember"] == 0),
            (df["Balance"] > 120000),
        ],
        [
            "Multi-Product Anomaly (3–4)",
            "German Senior Inactive",
            "Senior Inactive (46+)",
            "High-Balance Inactive",
            "High-Balance Active",
        ],
        default="Core Portfolio",
    )

    return df, validation


def segment_summary(
    df: pd.DataFrame,
    group_col: str,
    order: list[str] | None = None,
) -> pd.DataFrame:
    """Compute churn rate, customer share, churn share, balance at risk, and risk index."""
    total_n = len(df)
    total_churn = int(df["Exited"].sum())
    total_bal = float(df["Balance"].sum())
    overall_rate = float(df["Exited"].mean()) if total_n else 0.0

    grouped = (
        df.groupby(group_col, observed=True)
        .agg(
            Customers=("CustomerId", "count"),
            Churned=("Exited", "sum"),
            Retained=("Exited", lambda s: int((s == 0).sum())),
            ChurnRate=("Exited", "mean"),
            AvgAge=("Age", "mean"),
            AvgCreditScore=("CreditScore", "mean"),
            AvgTenure=("Tenure", "mean"),
            TotalBalance=("Balance", "sum"),
            AvgBalance=("Balance", "mean"),
            AvgSalary=("EstimatedSalary", "mean"),
            ChurnedBalance=("Balance", lambda s: float(s[df.loc[s.index, "Exited"] == 1].sum())),
            InactivePct=("IsActiveMember", lambda s: float((s == 0).mean() * 100)),
        )
        .reset_index()
    )

    grouped["Customers"] = grouped["Customers"].astype(int)
    grouped["Churned"] = grouped["Churned"].astype(int)
    grouped["Retained"] = grouped["Retained"].astype(int)
    grouped["ChurnRatePct"] = grouped["ChurnRate"] * 100
    grouped["CustomerSharePct"] = np.where(total_n > 0, grouped["Customers"] / total_n * 100, 0.0)
    grouped["ChurnContributionPct"] = np.where(total_churn > 0, grouped["Churned"] / total_churn * 100, 0.0)
    grouped["BalanceSharePct"] = np.where(total_bal > 0, grouped["TotalBalance"] / total_bal * 100, 0.0)
    total_churned_bal = float(df.loc[df["Exited"] == 1, "Balance"].sum())
    grouped["ChurnedBalanceSharePct"] = np.where(
        total_churned_bal > 0, grouped["ChurnedBalance"] / total_churned_bal * 100, 0.0
    )
    grouped["RiskIndex"] = np.where(overall_rate > 0, (grouped["ChurnRate"] / overall_rate) * 100, 0.0)

    if order is not None:
        cat_col = pd.Categorical(grouped[group_col].astype(str), categories=order, ordered=True)
        grouped = grouped.assign(_order=cat_col).sort_values("_order").drop(columns=["_order"]).reset_index(drop=True)

    return grouped


def compute_kpis(
    df: pd.DataFrame,
    high_balance_threshold: float = 120000.0,
    baseline_churn_rate: float | None = None,
) -> dict[str, Any]:
    """Compute core project KPIs for full or filtered DataFrame."""
    n = len(df)
    if n == 0:
        return {
            "total_customers": 0,
            "churned_customers": 0,
            "retained_customers": 0,
            "overall_churn_rate_pct": 0.0,
            "high_value_customers": 0,
            "high_value_churned": 0,
            "high_value_churn_rate_pct": 0.0,
            "high_value_churn_ratio": 0.0,
            "high_value_churn_share_pct": 0.0,
            "inactive_churn_rate_pct": 0.0,
            "active_churn_rate_pct": 0.0,
            "engagement_drop_pp": 0.0,
            "engagement_relative_risk": 0.0,
            "highest_geo": "N/A",
            "highest_geo_rate_pct": 0.0,
            "highest_geo_risk_index": 0.0,
            "geo_risk_indices": {},
            "total_balance": 0.0,
            "churned_balance": 0.0,
            "balance_at_risk_pct": 0.0,
            "churned_salary_exposure": 0.0,
            "avg_balance_churned": 0.0,
            "avg_balance_retained": 0.0,
        }

    churned = int(df["Exited"].sum())
    retained = n - churned
    overall_rate = churned / n
    ref_rate = overall_rate if baseline_churn_rate is None else baseline_churn_rate

    hv_df = df[df["Balance"] > high_balance_threshold]
    hv_n = len(hv_df)
    hv_churned = int(hv_df["Exited"].sum()) if hv_n else 0
    hv_rate = (hv_churned / hv_n) if hv_n else 0.0
    hv_ratio = (hv_rate / overall_rate) if overall_rate > 0 else 0.0
    hv_share_of_churn = (hv_churned / churned * 100) if churned > 0 else 0.0

    inactive_df = df[df["IsActiveMember"] == 0]
    active_df = df[df["IsActiveMember"] == 1]
    inact_rate = float(inactive_df["Exited"].mean()) if len(inactive_df) else 0.0
    act_rate = float(active_df["Exited"].mean()) if len(active_df) else 0.0
    eng_drop_pp = (inact_rate - act_rate) * 100
    eng_rr = (inact_rate / act_rate) if act_rate > 0 else 0.0

    geo_rates = df.groupby("Geography")["Exited"].mean().to_dict()
    geo_indices = {
        geo: round((rate / ref_rate * 100) if ref_rate > 0 else 0.0, 1)
        for geo, rate in sorted(geo_rates.items())
    }
    highest_geo = max(geo_rates, key=geo_rates.get) if geo_rates else "N/A"
    highest_geo_rate_pct = geo_rates[highest_geo] * 100 if geo_rates else 0.0
    highest_geo_risk_index = geo_indices.get(highest_geo, 0.0)

    total_bal = float(df["Balance"].sum())
    churned_bal = float(df.loc[df["Exited"] == 1, "Balance"].sum())
    bal_at_risk_pct = (churned_bal / total_bal * 100) if total_bal > 0 else 0.0
    churned_sal = float(df.loc[df["Exited"] == 1, "EstimatedSalary"].sum())
    avg_bal_churned = float(df.loc[df["Exited"] == 1, "Balance"].mean()) if churned else 0.0
    avg_bal_retained = float(df.loc[df["Exited"] == 0, "Balance"].mean()) if retained else 0.0

    return {
        "total_customers": n,
        "churned_customers": churned,
        "retained_customers": retained,
        "overall_churn_rate_pct": round(overall_rate * 100, 2),
        "high_value_customers": hv_n,
        "high_value_churned": hv_churned,
        "high_value_churn_rate_pct": round(hv_rate * 100, 2),
        "high_value_churn_ratio": round(hv_ratio, 2),
        "high_value_churn_share_pct": round(hv_share_of_churn, 2),
        "inactive_churn_rate_pct": round(inact_rate * 100, 2),
        "active_churn_rate_pct": round(act_rate * 100, 2),
        "engagement_drop_pp": round(eng_drop_pp, 2),
        "engagement_relative_risk": round(eng_rr, 2),
        "highest_geo": highest_geo,
        "highest_geo_rate_pct": round(highest_geo_rate_pct, 2),
        "highest_geo_risk_index": round(highest_geo_risk_index, 1),
        "geo_risk_indices": geo_indices,
        "total_balance": round(total_bal, 2),
        "churned_balance": round(churned_bal, 2),
        "balance_at_risk_pct": round(bal_at_risk_pct, 2),
        "churned_salary_exposure": round(churned_sal, 2),
        "avg_balance_churned": round(avg_bal_churned, 2),
        "avg_balance_retained": round(avg_bal_retained, 2),
    }


def chi2_independence_pvalue(df: pd.DataFrame, feature: str, target: str = "Exited") -> dict[str, float]:
    """Compute Pearson chi-square statistic, degrees of freedom, Cramér's V, and p-value."""
    ct = pd.crosstab(df[feature], df[target])
    observed = ct.to_numpy(dtype=float)
    row_sums = observed.sum(axis=1, keepdims=True)
    col_sums = observed.sum(axis=0, keepdims=True)
    total = observed.sum()
    expected = row_sums @ col_sums / total
    with np.errstate(divide="ignore", invalid="ignore"):
        chi2 = float(np.nansum((observed - expected) ** 2 / expected))
    r, c = observed.shape
    dof = (r - 1) * (c - 1)
    min_dim = min(r - 1, c - 1)
    cramers_v = math.sqrt(chi2 / (total * min_dim)) if total > 0 and min_dim > 0 else 0.0

    # Regularized upper incomplete gamma Q(dof/2, chi2/2) via series/continued fraction
    p_value = _chi2_sf(chi2, dof)
    return {
        "chi2": round(chi2, 3),
        "dof": int(dof),
        "p_value": p_value,
        "cramers_v": round(cramers_v, 4),
    }


def _gammaincc(a: float, x: float) -> float:
    """Upper regularized incomplete gamma Q(a, x) (Numerical Recipes)."""
    if x <= 0:
        return 1.0
    if a <= 0:
        return 0.0
    if x < a + 1.0:
        ap = a
        term = 1.0 / a
        total = term
        for _ in range(300):
            ap += 1.0
            term *= x / ap
            total += term
            if abs(term) < abs(total) * 1e-14:
                break
        p_val = total * math.exp(-x + a * math.log(x) - math.lgamma(a))
        return max(0.0, min(1.0, 1.0 - p_val))
    b = x + 1.0 - a
    c = 1.0 / 1e-30
    d = 1.0 / max(b, 1e-30)
    h = d
    for i in range(1, 300):
        an = -i * (i - a)
        b += 2.0
        d = an * d + b
        if abs(d) < 1e-30:
            d = 1e-30
        c = b + an / c
        if abs(c) < 1e-30:
            c = 1e-30
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < 1e-14:
            break
    q_val = math.exp(-x + a * math.log(x) - math.lgamma(a)) * h
    return max(0.0, min(1.0, q_val))


def _chi2_sf(chi2: float, dof: int) -> float:
    if dof <= 0 or chi2 <= 0:
        return 1.0
    return _gammaincc(dof / 2.0, chi2 / 2.0)


def welch_ttest(a: np.ndarray, b: np.ndarray) -> dict[str, float]:
    """Welch's two-sample t-test (normal/large-sample p-value approximation via erfc)."""
    n1, n2 = len(a), len(b)
    m1, m2 = float(np.mean(a)), float(np.mean(b))
    v1, v2 = float(np.var(a, ddof=1)), float(np.var(b, ddof=1))
    se = math.sqrt(v1 / n1 + v2 / n2)
    t_stat = (m1 - m2) / se if se > 0 else 0.0
    # Large-sample normal approximation (n > 2000 for both groups)
    p_val = math.erfc(abs(t_stat) / math.sqrt(2.0))
    return {
        "mean_churned": round(m1, 2),
        "mean_retained": round(m2, 2),
        "diff": round(m1 - m2, 2),
        "t_stat": round(t_stat, 3),
        "p_value": p_val,
    }


def format_eur(value: float, decimals: int = 0) -> str:
    """Format euro amounts concisely."""
    abs_val = abs(value)
    sign = "-" if value < 0 else ""
    if abs_val >= 1e9:
        return f"{sign}€{abs_val / 1e9:.2f}B"
    if abs_val >= 1e6:
        return f"{sign}€{abs_val / 1e6:.2f}M"
    if abs_val >= 1e3:
        return f"{sign}€{abs_val / 1e3:.1f}k"
    return f"{sign}€{abs_val:,.{decimals}f}"
