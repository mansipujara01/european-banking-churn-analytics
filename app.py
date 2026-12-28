"""European Banking Customer Segmentation & Churn Pattern Analytics Dashboard."""

from __future__ import annotations

import altair as alt
import numpy as np
import pandas as pd
import streamlit as st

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
    format_eur,
    load_and_prepare_data,
    segment_summary,
)

# ---------------------------------------------------------------------------
# Page configuration & corporate banking styling
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="European Banking Churn Analytics",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded",
)

NAVY = "#0F2942"
COBALT = "#1E5AA8"
TEAL = "#2A9D8F"
AMBER = "#D97706"
CRIMSON = "#C83E37"
SLATE = "#64748B"
LIGHT_GRAY = "#E2E8F0"

CHURN_COLORS = alt.Scale(domain=["Retained", "Churned"], range=[TEAL, CRIMSON])
GEO_COLORS = alt.Scale(domain=GEO_ORDER, range=[CRIMSON, COBALT, AMBER])

st.markdown(
    """
    <style>
        .block-container { padding-top: 1.5rem; padding-bottom: 2.5rem; max-width: 1400px; }
        div[data-testid="stMetric"] {
            background-color: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-top: 4px solid #0F2942;
            border-radius: 8px;
            padding: 14px 16px;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.05);
        }
        div[data-testid="stMetricLabel"] p {
            font-size: 0.78rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.04em;
            color: #475569;
        }
        div[data-testid="stMetricValue"] {
            font-size: 1.55rem;
            font-weight: 700;
            color: #0F2942;
        }
        .banner {
            background: linear-gradient(120deg, #0F2942 0%, #1E4E79 65%, #2A6F97 100%);
            color: #FFFFFF;
            padding: 20px 26px;
            border-radius: 10px;
            margin-bottom: 18px;
        }
        .banner h1 { color: #FFFFFF; margin: 0 0 6px 0; font-size: 1.65rem; font-weight: 700; }
        .banner p { color: #E2E8F0; margin: 0; font-size: 0.94rem; }
        .insight-box {
            background-color: #EFF6FF;
            border-left: 4px solid #1E5AA8;
            padding: 12px 16px;
            border-radius: 0 6px 6px 0;
            margin: 10px 0 16px 0;
            font-size: 0.9rem;
            color: #0F172A;
        }
        .risk-box {
            background-color: #FEF2F2;
            border-left: 4px solid #C83E37;
            padding: 12px 16px;
            border-radius: 0 6px 6px 0;
            margin: 10px 0 16px 0;
            font-size: 0.9rem;
            color: #0F172A;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data(show_spinner=False)
def get_data():
    return load_and_prepare_data()


df, validation = get_data()
BASE_KPIS = compute_kpis(df, high_balance_threshold=120000.0)
BASE_RATE = BASE_KPIS["overall_churn_rate_pct"] / 100.0

# ---------------------------------------------------------------------------
# Sidebar filters
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("### 🎛️ Portfolio Segment Filters")
    st.caption("All KPIs, charts, and drill-downs update dynamically.")

    sel_geo = st.multiselect("Geography", GEO_ORDER, default=GEO_ORDER)
    sel_age = st.multiselect("Age Group", AGE_ORDER, default=AGE_ORDER)
    sel_gender = st.multiselect("Gender", GENDER_ORDER, default=GENDER_ORDER)
    sel_bal = st.multiselect("Balance Segment", BALANCE_ORDER, default=BALANCE_ORDER)
    sel_eng = st.multiselect("Engagement Status", ["Active", "Inactive"], default=["Active", "Inactive"])

    with st.expander("Advanced Financial Filters", expanded=False):
        sel_cs = st.multiselect("Credit Score Band", CREDIT_ORDER, default=CREDIT_ORDER)
        sel_ten = st.multiselect("Tenure Group", TENURE_ORDER, default=TENURE_ORDER)
        sel_prod = st.multiselect("Number of Products", [1, 2, 3, 4], default=[1, 2, 3, 4])

    hv_threshold = st.slider(
        "High-Value Balance Threshold (€)",
        min_value=80000,
        max_value=160000,
        value=120000,
        step=5000,
        format="€%d",
        help="Defines premium customers for the High-Value Churn Ratio KPI and Explorer.",
    )

    st.divider()
    st.caption(
        f"**Dataset:** European_Bank.csv (Year {validation['years'][0]})  \n"
        f"**Records:** {validation['row_count']:,} validated · 0 nulls · 0 duplicates  \n"
        f"**PII Removed:** `Surname` dropped prior to modeling"
    )

# Apply filters
mask = (
    df["Geography"].isin(sel_geo)
    & df["AgeGroup"].astype(str).isin(sel_age)
    & df["Gender"].isin(sel_gender)
    & df["BalanceSegment"].astype(str).isin(sel_bal)
    & df["EngagementStatus"].isin(sel_eng)
    & df["CreditScoreBand"].astype(str).isin(sel_cs)
    & df["TenureGroup"].astype(str).isin(sel_ten)
    & df["NumOfProducts"].isin(sel_prod)
)
fdf = df.loc[mask].copy()

# ---------------------------------------------------------------------------
# Header banner
# ---------------------------------------------------------------------------
st.markdown(
    """
    <div class="banner">
        <h1>European Banking — Customer Segmentation &amp; Churn Pattern Analytics</h1>
        <p>Segmentation-driven retention intelligence across France, Germany &amp; Spain · Portfolio snapshot: FY 2025 (10,000 retail accounts · €764.9M total deposits)</p>
    </div>
    """,
    unsafe_allow_html=True,
)

if len(fdf) == 0:
    st.warning("No customers match the selected filters. Adjust one or more sidebar filters to view analytics.")
    st.stop()

kpis = compute_kpis(fdf, high_balance_threshold=float(hv_threshold), baseline_churn_rate=BASE_RATE)

is_filtered = len(fdf) < len(df)
if is_filtered:
    st.caption(
        f"Showing **{len(fdf):,}** of **{len(df):,}** customers "
        f"({len(fdf)/len(df)*100:.1f}% of portfolio) · High-Value threshold: **€{hv_threshold:,.0f}**"
    )

# ---------------------------------------------------------------------------
# Dynamic KPI Strip
# ---------------------------------------------------------------------------
c1, c2, c3, c4, c5 = st.columns(5)

rate_delta = kpis["overall_churn_rate_pct"] - BASE_KPIS["overall_churn_rate_pct"]
c1.metric(
    "Overall Churn Rate",
    f"{kpis['overall_churn_rate_pct']:.2f}%",
    delta=f"{rate_delta:+.2f} pp vs baseline" if is_filtered else f"{kpis['churned_customers']:,} / {kpis['total_customers']:,} exited",
    delta_color="inverse" if is_filtered else "off",
)
c2.metric(
    "High-Value Churn Ratio",
    f"{kpis['high_value_churn_ratio']:.2f}×",
    delta=f"{kpis['high_value_churn_rate_pct']:.1f}% churn (>€{hv_threshold//1000}k)",
    delta_color="off",
)
c3.metric(
    f"Peak Geo Risk ({kpis['highest_geo']})",
    f"{kpis['highest_geo_risk_index']:.1f}",
    delta=f"{kpis['highest_geo_rate_pct']:.2f}% churn (100 = baseline)",
    delta_color="off",
)
c4.metric(
    "Engagement Drop Indicator",
    f"+{kpis['engagement_drop_pp']:.2f} pp",
    delta=f"{kpis['engagement_relative_risk']:.2f}× inactive vs active",
    delta_color="off",
)
c5.metric(
    "Deposit Balance at Risk",
    format_eur(kpis["churned_balance"]),
    delta=f"{kpis['balance_at_risk_pct']:.1f}% of filtered deposits",
    delta_color="off",
)

st.write("")

# ---------------------------------------------------------------------------
# Core Analytics Tabs
# ---------------------------------------------------------------------------
tab1, tab2, tab3, tab4, tab5 = st.tabs(
    [
        "📊 Overall Summary",
        "🌍 Geography & Demographics",
        "👥 Age, Tenure & Engagement",
        "💎 High-Value Explorer",
        "🔎 Drill-Down & Data Audit",
    ]
)

# ===========================================================================
# TAB 1 — Overall Churn Summary & Segment Driver Ranking
# ===========================================================================
with tab1:
    col_l, col_r = st.columns([1.45, 1.0])

    with col_l:
        st.subheader("Segment-Wise Churn Rate & Risk Index")
        dim_map = {
            "Geography": ("Geography", GEO_ORDER),
            "Age Group": ("AgeGroup", AGE_ORDER),
            "Balance Segment": ("BalanceSegment", BALANCE_ORDER),
            "Product Tier": ("ProductTier", PRODUCT_ORDER),
            "Engagement Status": ("EngagementStatus", ["Inactive", "Active"]),
            "Gender": ("Gender", GENDER_ORDER),
            "Credit Score Band": ("CreditScoreBand", CREDIT_ORDER),
            "Tenure Group": ("TenureGroup", TENURE_ORDER),
            "Salary Band": ("SalaryBand", SALARY_ORDER),
            "Financial Stability Tier": ("StabilityTier", ["Lower Stability", "Moderate Stability", "High Stability"]),
        }
        chosen_label = st.selectbox("Select segmentation dimension", list(dim_map.keys()), index=1)
        dim_col, dim_order = dim_map[chosen_label]
        seg_df = segment_summary(fdf, dim_col, dim_order)
        seg_df[dim_col] = seg_df[dim_col].astype(str)

        baseline_rule = (
            alt.Chart(pd.DataFrame({"y": [kpis["overall_churn_rate_pct"]]}))
            .mark_rule(color=NAVY, strokeDash=[5, 4], strokeWidth=1.5)
            .encode(y="y:Q")
        )
        bars = (
            alt.Chart(seg_df)
            .mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
            .encode(
                x=alt.X(f"{dim_col}:N", sort=dim_order, title=chosen_label, axis=alt.Axis(labelAngle=0)),
                y=alt.Y("ChurnRatePct:Q", title="Churn Rate (%)"),
                color=alt.condition(
                    alt.datum.ChurnRatePct >= kpis["overall_churn_rate_pct"],
                    alt.value(CRIMSON),
                    alt.value(COBALT),
                ),
                tooltip=[
                    alt.Tooltip(f"{dim_col}:N", title=chosen_label),
                    alt.Tooltip("Customers:Q", format=","),
                    alt.Tooltip("Churned:Q", format=","),
                    alt.Tooltip("ChurnRatePct:Q", title="Churn Rate %", format=".2f"),
                    alt.Tooltip("CustomerSharePct:Q", title="Customer Share %", format=".1f"),
                    alt.Tooltip("ChurnContributionPct:Q", title="Share of Total Churn %", format=".1f"),
                    alt.Tooltip("RiskIndex:Q", title="Risk Index (100=avg)", format=".1f"),
                    alt.Tooltip("ChurnedBalance:Q", title="Churned Balance (€)", format=",.0f"),
                ],
            )
        )
        labels = bars.mark_text(dy=-8, fontWeight="bold", color=NAVY, fontSize=12).encode(
            text=alt.Text("ChurnRatePct:Q", format=".1f")
        )
        st.altair_chart((bars + baseline_rule + labels).properties(height=340), width="stretch")
        st.caption(f"Dashed line = filtered portfolio average (**{kpis['overall_churn_rate_pct']:.2f}%**). Red bars exceed the average.")

    with col_r:
        st.subheader("Statistical Driver Strength (Cramér's V)")
        test_features = [
            ("Product Count", "NumOfProducts"),
            ("Age Group", "AgeGroup"),
            ("Geography", "Geography"),
            ("Activity Status", "IsActiveMember"),
            ("Balance Segment", "BalanceSegment"),
            ("Gender", "Gender"),
            ("Stability Tier", "StabilityTier"),
            ("Credit Score Band", "CreditScoreBand"),
            ("Tenure Group", "TenureGroup"),
            ("Salary Band", "SalaryBand"),
            ("Credit Card", "HasCrCard"),
        ]
        v_rows = []
        for label, col in test_features:
            if fdf[col].nunique() >= 2 and fdf["Exited"].nunique() >= 2:
                stat = chi2_independence_pvalue(fdf, col)
                v_rows.append(
                    {
                        "Driver": label,
                        "CramersV": stat["cramers_v"],
                        "pValue": stat["p_value"],
                        "Significance": "Significant (p < 0.05)" if stat["p_value"] < 0.05 else "Not significant",
                    }
                )
        v_df = pd.DataFrame(v_rows).sort_values("CramersV", ascending=False)
        if not v_df.empty:
            v_chart = (
                alt.Chart(v_df)
                .mark_bar(cornerRadiusTopRight=4, cornerRadiusBottomRight=4)
                .encode(
                    y=alt.Y("Driver:N", sort="-x", title=None),
                    x=alt.X("CramersV:Q", title="Effect Size (Cramér's V)"),
                    color=alt.Color(
                        "Significance:N",
                        scale=alt.Scale(domain=["Significant (p < 0.05)", "Not significant"], range=[NAVY, "#94A3B8"]),
                        legend=alt.Legend(orient="bottom", title=None),
                    ),
                    tooltip=[
                        "Driver:N",
                        alt.Tooltip("CramersV:Q", title="Cramér's V", format=".4f"),
                        alt.Tooltip("pValue:Q", title="p-value", format=".2e"),
                        "Significance:N",
                    ],
                )
                .properties(height=340)
            )
            st.altair_chart(v_chart, width="stretch")
        else:
            st.info("Need at least two classes in both churn status and driver columns for chi-square effect size.")

    # Volume vs Churn Contribution vs Deposit-at-Risk
    st.subheader(f"Customer Share vs. Churn Contribution vs. Churned Deposits — {chosen_label}")
    share_long = seg_df.melt(
        id_vars=[dim_col],
        value_vars=["CustomerSharePct", "ChurnContributionPct", "ChurnedBalanceSharePct"],
        var_name="Metric",
        value_name="SharePct",
    )
    metric_rename = {
        "CustomerSharePct": "% of Customers",
        "ChurnContributionPct": "% of Churned Customers",
        "ChurnedBalanceSharePct": "% of Churned Deposits (€)",
    }
    share_long["Metric"] = share_long["Metric"].map(metric_rename)
    share_chart = (
        alt.Chart(share_long)
        .mark_bar(cornerRadiusTopLeft=3, cornerRadiusTopRight=3)
        .encode(
            x=alt.X(f"{dim_col}:N", sort=dim_order, title=chosen_label, axis=alt.Axis(labelAngle=0)),
            xOffset=alt.XOffset("Metric:N", sort=list(metric_rename.values())),
            y=alt.Y("SharePct:Q", title="Share (%)"),
            color=alt.Color(
                "Metric:N",
                scale=alt.Scale(
                    domain=list(metric_rename.values()),
                    range=[COBALT, AMBER, CRIMSON],
                ),
                legend=alt.Legend(orient="top", title=None),
            ),
            tooltip=[
                alt.Tooltip(f"{dim_col}:N", title=chosen_label),
                "Metric:N",
                alt.Tooltip("SharePct:Q", title="Share %", format=".2f"),
            ],
        )
        .properties(height=280)
    )
    st.altair_chart(share_chart, width="stretch")

    # Churned vs Retained continuous profile table
    st.subheader("Churned vs. Retained Customer Profile")
    prof_cols = ["Age", "Balance", "EstimatedSalary", "CreditScore", "Tenure", "NumOfProducts", "FinancialStabilityScore"]
    prof_rows = []
    for col in prof_cols:
        ch = fdf.loc[fdf["Exited"] == 1, col]
        re_ = fdf.loc[fdf["Exited"] == 0, col]
        prof_rows.append(
            {
                "Metric": col,
                "Churned Mean": ch.mean() if len(ch) else np.nan,
                "Retained Mean": re_.mean() if len(re_) else np.nan,
                "Difference (Churned − Retained)": (ch.mean() - re_.mean()) if len(ch) and len(re_) else np.nan,
                "Churned Median": ch.median() if len(ch) else np.nan,
                "Retained Median": re_.median() if len(re_) else np.nan,
            }
        )
    prof_df = pd.DataFrame(prof_rows)
    st.dataframe(
        prof_df.style.format(
            {
                "Churned Mean": "{:,.2f}",
                "Retained Mean": "{:,.2f}",
                "Difference (Churned − Retained)": "{:+,.2f}",
                "Churned Median": "{:,.2f}",
                "Retained Median": "{:,.2f}",
            },
            na_rep="—",
        ),
        width="stretch",
        hide_index=True,
    )

    st.markdown(
        """
        <div class="insight-box">
            <strong>Key Takeaway:</strong> Churn is concentrated in <em>behavioral and demographic</em> segments —
            not creditworthiness or tenure. <strong>Product count</strong>, <strong>age (46–60)</strong>,
            <strong>Germany</strong>, and <strong>member inactivity</strong> dominate effect size, while credit score,
            tenure, salary, and credit card ownership show negligible standalone separation.
        </div>
        """,
        unsafe_allow_html=True,
    )

# ===========================================================================
# TAB 2 — Geography & Comparative Demographic Analysis
# ===========================================================================
with tab2:
    g1, g2 = st.columns(2)

    with g1:
        st.subheader("Regional Churn Rate & Deposit Exposure")
        geo_df = segment_summary(fdf, "Geography", GEO_ORDER)
        geo_bar = (
            alt.Chart(geo_df)
            .mark_bar(cornerRadiusTopLeft=5, cornerRadiusTopRight=5)
            .encode(
                x=alt.X("Geography:N", sort=GEO_ORDER, axis=alt.Axis(labelAngle=0)),
                y=alt.Y("ChurnRatePct:Q", title="Churn Rate (%)"),
                color=alt.Color("Geography:N", scale=GEO_COLORS, legend=None),
                tooltip=[
                    "Geography:N",
                    alt.Tooltip("Customers:Q", format=","),
                    alt.Tooltip("Churned:Q", format=","),
                    alt.Tooltip("ChurnRatePct:Q", title="Churn Rate %", format=".2f"),
                    alt.Tooltip("RiskIndex:Q", title="Risk Index", format=".1f"),
                    alt.Tooltip("ChurnedBalance:Q", title="Churned Deposits (€)", format=",.0f"),
                    alt.Tooltip("ChurnedBalanceSharePct:Q", title="% of Churned Deposits", format=".1f"),
                ],
            )
        )
        geo_txt = geo_bar.mark_text(dy=-8, fontWeight="bold", color=NAVY).encode(
            text=alt.Text("ChurnRatePct:Q", format=".1f")
        )
        st.altair_chart((geo_bar + geo_txt).properties(height=310), width="stretch")

    with g2:
        st.subheader("Zero-Balance Composition Diagnostic")
        gb_comp = (
            fdf.groupby(["Geography", "BalanceSegment"], observed=True)
            .agg(Customers=("CustomerId", "count"), Churned=("Exited", "sum"))
            .reset_index()
        )
        gb_comp["BalanceSegment"] = gb_comp["BalanceSegment"].astype(str)
        gb_comp["ChurnRatePct"] = np.where(gb_comp["Customers"] > 0, gb_comp["Churned"] / gb_comp["Customers"] * 100, 0.0)
        comp_chart = (
            alt.Chart(gb_comp)
            .mark_bar()
            .encode(
                x=alt.X("Geography:N", sort=GEO_ORDER, axis=alt.Axis(labelAngle=0)),
                y=alt.Y("Customers:Q", stack="normalize", title="Share of Regional Accounts", axis=alt.Axis(format="%")),
                color=alt.Color(
                    "BalanceSegment:N",
                    sort=BALANCE_ORDER,
                    scale=alt.Scale(domain=BALANCE_ORDER, range=["#CBD5E1", COBALT, NAVY]),
                    legend=alt.Legend(orient="top", title=None),
                ),
                tooltip=[
                    "Geography:N",
                    "BalanceSegment:N",
                    alt.Tooltip("Customers:Q", format=","),
                    alt.Tooltip("ChurnRatePct:Q", title="Churn Rate %", format=".2f"),
                ],
            )
            .properties(height=310)
        )
        st.altair_chart(comp_chart, width="stretch")

    st.markdown(
        """
        <div class="risk-box">
            <strong>Diagnostic Finding — The German Balance Confounder:</strong> In the full dataset, <strong>48.2%</strong> of French
            and <strong>48.4%</strong> of Spanish accounts hold €0 balances, whereas <strong>0.0%</strong> of German accounts hold €0.
            Crucially, even <em>within funded accounts only</em>, Germany still churns at <strong>31–33%</strong> — roughly
            <strong>1.6–2.0×</strong> France and Spain. Germany's higher risk is a structural regional effect, not merely a balance-mix artifact.
        </div>
        """,
        unsafe_allow_html=True,
    )

    h1, h2 = st.columns(2)

    with h1:
        st.subheader("Geography × Age Group Interaction (Churn %)")
        ga = (
            fdf.groupby(["Geography", "AgeGroup"], observed=True)
            .agg(Customers=("CustomerId", "count"), Churned=("Exited", "sum"))
            .reset_index()
        )
        ga["AgeGroup"] = ga["AgeGroup"].astype(str)
        ga["ChurnRatePct"] = np.where(ga["Customers"] > 0, ga["Churned"] / ga["Customers"] * 100, 0.0)
        ga_rect = (
            alt.Chart(ga)
            .mark_rect(cornerRadius=4, stroke="#FFFFFF", strokeWidth=2)
            .encode(
                x=alt.X("AgeGroup:N", sort=AGE_ORDER, title="Age Group", axis=alt.Axis(labelAngle=0)),
                y=alt.Y("Geography:N", sort=GEO_ORDER, title=None),
                color=alt.Color(
                    "ChurnRatePct:Q",
                    title="Churn %",
                    scale=alt.Scale(scheme="orangered", domain=[0, 75]),
                ),
                tooltip=[
                    "Geography:N",
                    "AgeGroup:N",
                    alt.Tooltip("Customers:Q", format=","),
                    alt.Tooltip("Churned:Q", format=","),
                    alt.Tooltip("ChurnRatePct:Q", title="Churn Rate %", format=".2f"),
                ],
            )
        )
        ga_txt = (
            alt.Chart(ga)
            .mark_text(fontWeight="bold", fontSize=12)
            .encode(
                x=alt.X("AgeGroup:N", sort=AGE_ORDER),
                y=alt.Y("Geography:N", sort=GEO_ORDER),
                text=alt.Text("ChurnRatePct:Q", format=".1f"),
                color=alt.condition(alt.datum.ChurnRatePct > 38, alt.value("white"), alt.value("#0F172A")),
            )
        )
        st.altair_chart((ga_rect + ga_txt).properties(height=270), width="stretch")

    with h2:
        st.subheader("Geography × Gender Churn Gap (%)")
        gg = (
            fdf.groupby(["Geography", "Gender"], observed=True)
            .agg(Customers=("CustomerId", "count"), Churned=("Exited", "sum"))
            .reset_index()
        )
        gg["ChurnRatePct"] = np.where(gg["Customers"] > 0, gg["Churned"] / gg["Customers"] * 100, 0.0)
        gg_chart = (
            alt.Chart(gg)
            .mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
            .encode(
                x=alt.X("Geography:N", sort=GEO_ORDER, axis=alt.Axis(labelAngle=0)),
                xOffset=alt.XOffset("Gender:N", sort=GENDER_ORDER),
                y=alt.Y("ChurnRatePct:Q", title="Churn Rate (%)"),
                color=alt.Color(
                    "Gender:N",
                    scale=alt.Scale(domain=GENDER_ORDER, range=[CRIMSON, COBALT]),
                    legend=alt.Legend(orient="top", title=None),
                ),
                tooltip=[
                    "Geography:N",
                    "Gender:N",
                    alt.Tooltip("Customers:Q", format=","),
                    alt.Tooltip("Churned:Q", format=","),
                    alt.Tooltip("ChurnRatePct:Q", title="Churn Rate %", format=".2f"),
                ],
            )
            .properties(height=270)
        )
        st.altair_chart(gg_chart, width="stretch")

    st.subheader("Geography × Positive-Balance Segment Churn (%)")
    gb_bar = (
        alt.Chart(gb_comp)
        .mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
        .encode(
            x=alt.X("Geography:N", sort=GEO_ORDER, axis=alt.Axis(labelAngle=0)),
            xOffset=alt.XOffset("BalanceSegment:N", sort=BALANCE_ORDER),
            y=alt.Y("ChurnRatePct:Q", title="Churn Rate (%)"),
            color=alt.Color(
                "BalanceSegment:N",
                sort=BALANCE_ORDER,
                scale=alt.Scale(domain=BALANCE_ORDER, range=["#94A3B8", COBALT, NAVY]),
                legend=alt.Legend(orient="top", title=None),
            ),
            tooltip=[
                "Geography:N",
                "BalanceSegment:N",
                alt.Tooltip("Customers:Q", format=","),
                alt.Tooltip("Churned:Q", format=","),
                alt.Tooltip("ChurnRatePct:Q", title="Churn Rate %", format=".2f"),
            ],
        )
        .properties(height=260)
    )
    st.altair_chart(gb_bar, width="stretch")

# ===========================================================================
# TAB 3 — Age, Tenure, Product & Engagement
# ===========================================================================
with tab3:
    t1, t2 = st.columns(2)

    with t1:
        st.subheader("Age Distribution: Churned vs. Retained")
        age_hist = (
            alt.Chart(fdf)
            .mark_bar(opacity=0.8)
            .encode(
                x=alt.X("Age:Q", bin=alt.Bin(step=3), title="Customer Age"),
                y=alt.Y("count():Q", stack=True, title="Customer Count"),
                color=alt.Color("ChurnLabel:N", scale=CHURN_COLORS, legend=alt.Legend(orient="top", title=None)),
                tooltip=["ChurnLabel:N", alt.Tooltip("count():Q", title="Customers", format=",")],
            )
            .properties(height=300)
        )
        st.altair_chart(age_hist, width="stretch")

    with t2:
        st.subheader("Tenure-by-Year Churn Stability (0–10 Years)")
        ten_yr = segment_summary(fdf, "Tenure")
        ten_line = (
            alt.Chart(ten_yr)
            .mark_line(point=alt.OverlayMarkDef(filled=True, size=80, color=COBALT), color=COBALT, strokeWidth=2.5)
            .encode(
                x=alt.X("Tenure:O", title="Tenure (Years with Bank)", axis=alt.Axis(labelAngle=0)),
                y=alt.Y("ChurnRatePct:Q", title="Churn Rate (%)", scale=alt.Scale(zero=False)),
                tooltip=[
                    alt.Tooltip("Tenure:O", title="Years"),
                    alt.Tooltip("Customers:Q", format=","),
                    alt.Tooltip("Churned:Q", format=","),
                    alt.Tooltip("ChurnRatePct:Q", title="Churn Rate %", format=".2f"),
                ],
            )
        )
        ten_avg = (
            alt.Chart(pd.DataFrame({"y": [kpis["overall_churn_rate_pct"]]}))
            .mark_rule(color=CRIMSON, strokeDash=[5, 4])
            .encode(y="y:Q")
        )
        st.altair_chart((ten_line + ten_avg).properties(height=300), width="stretch")

    p1, p2, p3 = st.columns(3)

    with p1:
        st.subheader("Product Count Cliff (1–4 Products)")
        prod_df = segment_summary(fdf, "ProductTier", PRODUCT_ORDER)
        prod_df["ProductTier"] = prod_df["ProductTier"].astype(str)
        prod_df["RiskBand"] = np.select(
            [prod_df["ChurnRatePct"] > 50, prod_df["ChurnRatePct"] < 15],
            ["Severe (>50%)", "Optimal (<15%)"],
            default="Elevated (15–50%)",
        )
        prod_bar = (
            alt.Chart(prod_df)
            .mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
            .encode(
                x=alt.X("ProductTier:N", sort=PRODUCT_ORDER, title=None, axis=alt.Axis(labelAngle=0)),
                y=alt.Y("ChurnRatePct:Q", title="Churn Rate (%)", scale=alt.Scale(domain=[0, 108])),
                color=alt.Color(
                    "RiskBand:N",
                    scale=alt.Scale(
                        domain=["Optimal (<15%)", "Elevated (15–50%)", "Severe (>50%)"],
                        range=[TEAL, AMBER, CRIMSON],
                    ),
                    legend=None,
                ),
                tooltip=[
                    "ProductTier:N",
                    alt.Tooltip("Customers:Q", format=","),
                    alt.Tooltip("Churned:Q", format=","),
                    alt.Tooltip("ChurnRatePct:Q", title="Churn Rate %", format=".2f"),
                ],
            )
        )
        prod_txt = prod_bar.mark_text(dy=-8, fontWeight="bold", color=NAVY).encode(text=alt.Text("ChurnRatePct:Q", format=".1f"))
        st.altair_chart((prod_bar + prod_txt).properties(height=265), width="stretch")

    with p2:
        st.subheader("Engagement Drop (Active vs. Inactive)")
        eng_df = (
            fdf.groupby(["Geography", "EngagementStatus"], observed=True)
            .agg(Customers=("CustomerId", "count"), Churned=("Exited", "sum"))
            .reset_index()
        )
        eng_df["ChurnRatePct"] = np.where(eng_df["Customers"] > 0, eng_df["Churned"] / eng_df["Customers"] * 100, 0.0)
        eng_chart = (
            alt.Chart(eng_df)
            .mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
            .encode(
                x=alt.X("Geography:N", sort=GEO_ORDER, axis=alt.Axis(labelAngle=0)),
                xOffset=alt.XOffset("EngagementStatus:N", sort=["Active", "Inactive"]),
                y=alt.Y("ChurnRatePct:Q", title="Churn Rate (%)"),
                color=alt.Color(
                    "EngagementStatus:N",
                    scale=alt.Scale(domain=["Active", "Inactive"], range=[TEAL, CRIMSON]),
                    legend=alt.Legend(orient="top", title=None),
                ),
                tooltip=["Geography:N", "EngagementStatus:N", alt.Tooltip("Customers:Q", format=","), alt.Tooltip("ChurnRatePct:Q", format=".2f")],
            )
            .properties(height=265)
        )
        st.altair_chart(eng_chart, width="stretch")

    with p3:
        st.subheader("Financial Stability Tier vs. Churn")
        stab_df = segment_summary(fdf, "StabilityTier", ["Lower Stability", "Moderate Stability", "High Stability"])
        stab_df["StabilityTier"] = stab_df["StabilityTier"].astype(str)
        stab_chart = (
            alt.Chart(stab_df)
            .mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
            .encode(
                x=alt.X("StabilityTier:N", sort=["Lower Stability", "Moderate Stability", "High Stability"], title=None, axis=alt.Axis(labelAngle=0)),
                y=alt.Y("ChurnRatePct:Q", title="Churn Rate (%)"),
                color=alt.Color("StabilityTier:N", scale=alt.Scale(domain=["Lower Stability", "Moderate Stability", "High Stability"], range=["#64748B", COBALT, NAVY]), legend=None),
                tooltip=["StabilityTier:N", alt.Tooltip("Customers:Q", format=","), alt.Tooltip("ChurnRatePct:Q", format=".2f"), alt.Tooltip("ChurnedBalance:Q", title="Churned Bal (€)", format=",.0f")],
            )
        )
        stab_txt = stab_chart.mark_text(dy=-8, fontWeight="bold", color=NAVY).encode(text=alt.Text("ChurnRatePct:Q", format=".1f"))
        st.altair_chart((stab_chart + stab_txt).properties(height=265), width="stretch")

    st.markdown(
        """
        <div class="insight-box">
            <strong>Product &amp; Engagement Insight:</strong> Customers holding <strong>2 products</strong> are the retention sweet spot
            (<strong>7.58%</strong> churn in the full portfolio), whereas <strong>3-product (82.7%)</strong> and <strong>4-product (100%)</strong>
            holders exhibit severe attrition—warranting immediate product-bundling, fee, and cross-sell UX audits. Meanwhile,
            <strong>inactivity nearly doubles churn</strong> across every country.
        </div>
        """,
        unsafe_allow_html=True,
    )

# ===========================================================================
# TAB 4 — High-Value Customer Churn Explorer
# ===========================================================================
with tab4:
    hv_df = fdf[fdf["Balance"] > hv_threshold].copy()
    hv_churned = hv_df[hv_df["Exited"] == 1]

    m1, m2, m3, m4 = st.columns(4)
    m1.metric(f"High-Value Customers (>€{hv_threshold//1000}k)", f"{len(hv_df):,}", f"{len(hv_df)/len(fdf)*100:.1f}% of filtered")
    m2.metric("High-Value Churned", f"{int(hv_df['Exited'].sum()):,}", f"{(hv_df['Exited'].mean()*100 if len(hv_df) else 0):.2f}% churn rate")
    m3.metric("High-Value Deposit at Risk", format_eur(hv_churned["Balance"].sum()), f"{(hv_churned['Balance'].sum()/max(kpis['churned_balance'],1)*100):.1f}% of churned deposits")
    m4.metric("Avg Balance (HV Churned)", format_eur(hv_churned["Balance"].mean() if len(hv_churned) else 0), f"Salary exp: {format_eur(hv_churned['EstimatedSalary'].sum())}")

    sc1, sc2 = st.columns([1.35, 1.0])

    with sc1:
        st.subheader("Balance vs. Estimated Salary Explorer")
        plot_df = fdf.sample(n=min(2500, len(fdf)), random_state=42) if len(fdf) > 2500 else fdf
        scatter = (
            alt.Chart(plot_df)
            .mark_circle(size=38, opacity=0.6)
            .encode(
                x=alt.X("EstimatedSalary:Q", title="Estimated Annual Salary (€)", axis=alt.Axis(format="~s")),
                y=alt.Y("Balance:Q", title="Account Balance (€)", axis=alt.Axis(format="~s")),
                color=alt.Color("ChurnLabel:N", scale=CHURN_COLORS, legend=alt.Legend(orient="top", title=None)),
                tooltip=[
                    "CustomerId:Q",
                    "Geography:N",
                    "Age:Q",
                    "Gender:N",
                    alt.Tooltip("Balance:Q", format=",.0f"),
                    alt.Tooltip("EstimatedSalary:Q", format=",.0f"),
                    "NumOfProducts:Q",
                    "EngagementStatus:N",
                    "ChurnLabel:N",
                ],
            )
            .properties(height=350)
        )
        thresh_line = (
            alt.Chart(pd.DataFrame({"y": [hv_threshold]}))
            .mark_rule(color=NAVY, strokeDash=[6, 4], strokeWidth=1.8)
            .encode(y="y:Q")
        )
        st.altair_chart(scatter + thresh_line, width="stretch")
        st.caption(f"Sampled up to 2,500 accounts for responsive rendering. Dashed line = High-Value cutoff (€{hv_threshold:,.0f}).")

    with sc2:
        st.subheader("Balance × Salary Churn Heatmap (%)")
        bs = (
            fdf.groupby(["BalanceSegment", "SalaryBand"], observed=True)
            .agg(Customers=("CustomerId", "count"), Churned=("Exited", "sum"))
            .reset_index()
        )
        bs["BalanceSegment"] = bs["BalanceSegment"].astype(str)
        bs["SalaryBand"] = bs["SalaryBand"].astype(str)
        bs["ChurnRatePct"] = np.where(bs["Customers"] > 0, bs["Churned"] / bs["Customers"] * 100, 0.0)
        bs_rect = (
            alt.Chart(bs)
            .mark_rect(cornerRadius=4, stroke="#FFFFFF", strokeWidth=2)
            .encode(
                x=alt.X("SalaryBand:N", sort=SALARY_ORDER, title="Salary Band", axis=alt.Axis(labelAngle=-15)),
                y=alt.Y("BalanceSegment:N", sort=BALANCE_ORDER, title=None),
                color=alt.Color("ChurnRatePct:Q", title="Churn %", scale=alt.Scale(scheme="blues", domain=[10, 30])),
                tooltip=[
                    "BalanceSegment:N",
                    "SalaryBand:N",
                    alt.Tooltip("Customers:Q", format=","),
                    alt.Tooltip("Churned:Q", format=","),
                    alt.Tooltip("ChurnRatePct:Q", title="Churn Rate %", format=".2f"),
                ],
            )
        )
        bs_txt = (
            alt.Chart(bs)
            .mark_text(fontWeight="bold", fontSize=11)
            .encode(
                x=alt.X("SalaryBand:N", sort=SALARY_ORDER),
                y=alt.Y("BalanceSegment:N", sort=BALANCE_ORDER),
                text=alt.Text("ChurnRatePct:Q", format=".1f"),
                color=alt.condition(alt.datum.ChurnRatePct > 22, alt.value("white"), alt.value("#0F172A")),
            )
        )
        st.altair_chart((bs_rect + bs_txt).properties(height=320), width="stretch")

    # Interactive Annual Deposit Margin Risk & Retention ROI Calculator
    st.subheader("Revenue Risk & Retention Impact Simulator (Illustrative)")
    r1, r2, r3 = st.columns(3)
    nim_pct = r1.slider("Assumed Net Interest Margin (%)", min_value=0.5, max_value=4.0, value=2.0, step=0.25)
    save_pct = r2.slider("Target Churn Reduction (%)", min_value=5, max_value=40, value=20, step=5)
    fee_per_acct = r3.slider("Avg Annual Fee Revenue / Customer (€)", min_value=0, max_value=300, value=120, step=20)

    total_bal_risk = kpis["churned_balance"]
    annual_nim_risk = total_bal_risk * (nim_pct / 100.0)
    annual_fee_risk = kpis["churned_customers"] * fee_per_acct
    total_annual_rev_risk = annual_nim_risk + annual_fee_risk
    recoverable_rev = total_annual_rev_risk * (save_pct / 100.0)
    recoverable_bal = total_bal_risk * (save_pct / 100.0)

    s1, s2, s3, s4 = st.columns(4)
    s1.metric("Est. Annual NIM Risk", format_eur(annual_nim_risk))
    s2.metric("Est. Annual Fee Risk", format_eur(annual_fee_risk))
    s3.metric("Total Annual Revenue Risk", format_eur(total_annual_rev_risk))
    s4.metric(f"Recoverable @ {save_pct}% Save", format_eur(recoverable_rev), f"{format_eur(recoverable_bal)} deposits retained")

    st.subheader("Priority Risk Persona Breakdown")
    rp_df = segment_summary(fdf, "RiskPersona").sort_values("ChurnRatePct", ascending=False)
    st.dataframe(
        rp_df[
            ["RiskPersona", "Customers", "Churned", "ChurnRatePct", "ChurnContributionPct", "RiskIndex", "ChurnedBalance", "ChurnedBalanceSharePct"]
        ].style.format(
            {
                "Customers": "{:,.0f}",
                "Churned": "{:,.0f}",
                "ChurnRatePct": "{:.2f}%",
                "ChurnContributionPct": "{:.1f}%",
                "RiskIndex": "{:.1f}",
                "ChurnedBalance": "€{:,.0f}",
                "ChurnedBalanceSharePct": "{:.1f}%",
            }
        ),
        width="stretch",
        hide_index=True,
    )

# ===========================================================================
# TAB 5 — Customer Drill-Down & Data Validation Audit
# ===========================================================================
with tab5:
    st.subheader("Customer-Level Drill-Down Explorer")
    d1, d2, d3 = st.columns([1.2, 1.0, 1.0])
    persona_opts = ["All Personas"] + sorted(fdf["RiskPersona"].unique().tolist())
    sel_persona = d1.selectbox("Filter by Risk Persona", persona_opts)
    churn_filter = d2.selectbox("Account Status", ["All", "Churned Only", "Retained Only"])
    id_search = d3.text_input("Search CustomerId", value="").strip()

    drill = fdf.copy()
    if sel_persona != "All Personas":
        drill = drill[drill["RiskPersona"] == sel_persona]
    if churn_filter == "Churned Only":
        drill = drill[drill["Exited"] == 1]
    elif churn_filter == "Retained Only":
        drill = drill[drill["Exited"] == 0]
    if id_search:
        drill = drill[drill["CustomerId"].astype(str).str.contains(id_search, na=False)]

    drill_sorted = drill.sort_values(["Exited", "Balance"], ascending=[False, False])
    st.caption(f"Showing top 200 of **{len(drill_sorted):,}** matching accounts (sorted by churn status, then balance descending).")

    display_cols = [
        "CustomerId",
        "Geography",
        "Gender",
        "Age",
        "AgeGroup",
        "Tenure",
        "CreditScore",
        "Balance",
        "EstimatedSalary",
        "NumOfProducts",
        "EngagementStatus",
        "FinancialStabilityScore",
        "RiskPersona",
        "ChurnLabel",
    ]
    st.dataframe(
        drill_sorted[display_cols].head(200).style.format(
            {
                "Balance": "€{:,.2f}",
                "EstimatedSalary": "€{:,.2f}",
                "FinancialStabilityScore": "{:.1f}",
            }
        ),
        width="stretch",
        hide_index=True,
    )

    csv_bytes = drill_sorted[display_cols].to_csv(index=False).encode("utf-8")
    st.download_button(
        "⬇️ Download Filtered Cohort (CSV)",
        data=csv_bytes,
        file_name="european_bank_churn_filtered.csv",
        mime="text/csv",
    )

    with st.expander("Data Validation & Methodology Audit", expanded=False):
        v1, v2 = st.columns(2)
        with v1:
            st.markdown("**Dataset Integrity Checks**")
            st.json(
                {
                    "row_count": validation["row_count"],
                    "column_count": validation["column_count"],
                    "years_present": validation["years"],
                    "total_nulls": validation["total_nulls"],
                    "exact_duplicates": validation["exact_duplicates"],
                    "duplicate_customer_ids": validation["duplicate_customer_ids"],
                    "product_values": validation["product_values"],
                    "products_valid": validation["products_valid"],
                    "binary_checks": validation["binary_checks"],
                }
            )
        with v2:
            st.markdown("**Segmentation Definitions**")
            st.markdown(
                """
                - **Geography:** France, Spain, Germany
                - **Age Group:** `<30` (18–29), `30–45`, `46–60`, `60+` (61–92)
                - **Credit Score Band:** Low (`<600`), Medium (`600–700`), High (`>700`)
                - **Tenure Group:** New (`0–2 yrs`), Mid-term (`3–6 yrs`), Long-term (`7–10 yrs`)
                - **Balance Segment:** Zero-balance (`€0`), Low-balance (`€1–€120k`), High-balance (`>€120k`)
                - **Geographic Risk Index:** `(Regional Churn Rate / Portfolio Baseline) × 100`
                - **Engagement Drop Indicator:** `Inactive Churn Rate − Active Churn Rate (pp)`
                - **Financial Stability Score:** Min-max weighted index (35% Credit Score, 30% Balance, 20% Salary, 15% Tenure)
                - **PII Handling:** `Surname` excluded prior to analysis; `Year` constant (`2025`).
                """
            )
