# Executive Summary: Retail Banking Churn & Deposit Stability in Europe

**Prepared For:** Government, Central Bank, and Financial Supervisory Stakeholders  
**Scope:** Cross-sectional retail banking portfolio — France, Germany, and Spain (`FY 2025`)  
**Sample:** 10,000 validated customer accounts · **€764.86M** total deposits  
**Companion Assets:** Interactive Streamlit Analytics Dashboard (`app.py`) & Full Research Paper (`Research_Paper_European_Banking_Churn.md`)

---

## Headline Assessment

Retail customer churn is not merely a commercial marketing concern—it is a **concentrated deposit-stability and consumer-outcome risk**. Across 10,000 European retail accounts in FY 2025:

- **20.37% of customers exited** (`2,037` accounts), representing **€185.59M in lost deposits** (**24.26%** of total funding).
- **High-value balances churn faster than the average account:** customers holding `>€120,000` churn at **24.05%** (`1.18×` portfolio baseline) and represent **59.3% (€110.08M)** of all churned deposits.
- **Risk is heavily concentrated in three structural pockets**—Germany, mature mid-career households (`46–60`), and customers holding `3–4` banking products. Just **11.3% of accounts** (our top three risk personas) generate **40.3% of all exits** and **€73.20M** in deposit outflows.

---

## Core KPI Scorecard

| Key Performance Indicator | Observed Value | Supervisory Implication |
| --- | --- | --- |
| **Overall Churn Rate** | **20.37%** (`2,037 / 10,000`) | 1 in 5 retail relationships lost in FY 2025 |
| **Deposit Balance at Risk** | **€185.59M** (`24.26%` of deposits) | Outflow share exceeds headcount churn by **+3.89 pp** |
| **Geographic Risk Index** *(100 = avg)* | **Germany: 159.3** · Spain: 81.9 · France: 79.3 | Germany accounts for **52.79%** (`€97.97M`) of lost deposits |
| **High-Value Churn Ratio** *(>€120k)* | **1.18×** (`24.05%` churn) | Deposit concentration amplifies liquidity sensitivity |
| **Engagement Drop Indicator** | **+12.58 pp** (`1.88×` inactive vs. active) | Inactive clients drive **63.9%** of all exits (`€118.47M`) |

---

## Four Priority Findings for Policy & Oversight

### 1. Regional Deposit Concentration Risk (Germany)
Although Germany accounts for only **25.1%** of customers (`2,509`), it generates **40.0% of exits** (`32.44%` churn) and **52.8% of total churned deposits (€97.97M)**. Notably, Germany has **0.0% zero-balance accounts** compared to ~48% in France and Spain; even *after* controlling for positive balances, German churn remains **1.6–2.0×** higher than France and Spain. Cross-border liquidity monitoring should assess whether regional competitive pricing or digital disruption is driving heightened deposit flight in Germany.

### 2. Potential Product-Bundling Friction (`3–4` Product Cliff)
Churn follows a severe U-shape with relationship depth: **27.7%** (1 product), **7.6%** (2 products — retention optimum), **82.7%** (3 products), and **100.0%** (4 products). While 3–4 product holders are small in count (`326` accounts), their near-total attrition (`85.9%` combined, `€24.51M` lost) represents a clear consumer-protection and product-governance flag warranting supervisory review of bundling terms, fee structures, and suitability assessments.

### 3. Demographic Concentration & Persistent Gender Gap
- **Mid-Career / Pre-Retirement Cohort (`46–60`):** Churns at **51.12%** (Risk Index **251**). In Germany, inactive clients aged `46–60` exhibit **80.80% churn** (`223 / 276` accounts, `€26.86M` lost).
- **Consistent Gender Attrition Gap:** Female customers churn **7.6–9.7 percentage points** more than male customers across **all three countries** (`25.07%` vs. `16.46%` overall; Germany `37.55%` vs. `27.81%`). Examining product accessibility, advisory quality, and financial-inclusion barriers for female customers is strongly advisable.

### 4. Financial Stability Does Not Anchor Deposits
Conventional credit-risk metrics (`CreditScore`: `p = 0.075`), account length (`Tenure`: `p = 0.253`), and estimated income (`Salary`: `p = 0.470`) fail to predict attrition. In fact, customers in the highest composite **Financial Stability Tier** churn *more* (`23.25%`) than those in the lowest tier (`18.08%`), accounting for **€95.99M** in outflows. Traditional credit-risk dashboards alone are blind to deposit-flight exposure.

---

## Recommended Policy & Governance Actions

| Priority | Action Area | Target Stakeholder | Horizon | Expected Impact |
| --- | --- | --- | --- | --- |
| **P1** | **Product-Governance Audit on 3–4 Product Accounts** — assess fee stacking, mis-selling, and switching friction | Consumer Protection / Conduct Regulators & Bank Risk Teams | 0–90 days | Address `85.9%` churn anomaly; strengthen consumer trust |
| **P1** | **Regional Deposit-Volatility Stress Testing** — segment liquidity outflow assumptions by country & account activity (especially Germany) | Macroprudential & Central Bank Supervisors | 0–90 days | Better capture elevated German & inactive deposit beta |
| **P2** | **Early-Warning Activity Reporting** — encourage institutions to track inactive high-balance shares as leading liquidity indicators | Bank Boards & Prudential Oversight | 3–6 months | Early mitigation of `€118.5M`-scale inactive outflows |
| **P2** | **Gender & Age Equity Review** — examine drivers behind the persistent `46–60` spike and `+8.6 pp` female attrition gap | Consumer Inclusion & Retail Banking Leadership | 6–12 months | Reduce systemic demographic exit disparities |
| **P3** | **Longitudinal Data Standards** — move from single-year snapshots (`Year = 2025`) to multi-year cohort reporting including interest-rate spreads | Data Governance & Supervisory Analytics | 6–18 months | Enable causal assessment of rate-driven switching |

---

## Indicative Economic Exposure Note

Under an illustrative `2.0%` net interest margin and `€120/account` annual fee assumption (exact pricing schedules are external to this dataset), the observed FY 2025 churn equates to approximately **€3.96M/year in forgone revenue** and **€185.59M in deposit funding**—with a targeted **20% churn reduction** capable of retaining **€37.1M in deposits** and **~€0.79M/year in revenue** inside this 10,000-account sample alone. Scaled across national retail banking books, targeted segmentation-based retention meaningfully reinforces both institutional profitability and systemic funding resilience.
