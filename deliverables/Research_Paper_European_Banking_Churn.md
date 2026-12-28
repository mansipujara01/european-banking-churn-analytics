# Customer Segmentation & Churn Pattern Analytics in European Banking

**Domain:** Retail Banking · Financial Stability & Customer Retention Analytics  
**Geographic Scope:** France, Germany, Spain  
**Portfolio Snapshot:** FY 2025 (`n = 10,000` customer records · `€764.86M` total deposits)  
**Deliverable Type:** Research Paper (Exploratory Data Analysis, Statistical Findings, Strategic Recommendations)

---

## Abstract

Customer attrition in retail banking erodes lifetime value, raises acquisition expenditure, and destabilizes core deposit funding. This study conducts a systematic, segmentation-driven analysis of 10,000 European retail banking customer records from FY 2025 spanning France (`n = 5,014`), Germany (`n = 2,509`), and Spain (`n = 2,477`). The portfolio exhibits an **overall churn rate of 20.37%** (`2,037` exited accounts), but deposit exposure is disproportionately skewed: churned customers hold **€185.59M in deposits**, representing **24.26% of total portfolio balances (€764.86M)**—nearly 4 percentage points above headcount churn.

Chi-square independence testing and Cramér's V effect-size ranking reveal that attrition is overwhelmingly driven by **product count** (`V = 0.3878`), **age group** (`V = 0.3509`), **geography** (`V = 0.1736`), **account activity status** (`V = 0.1561`), **balance segment** (`V = 0.1224`), and **gender** (`V = 0.1065`). By contrast, credit score band (`p = 0.075`), tenure group (`p = 0.253`), estimated salary band (`p = 0.470`), and credit card ownership (`p = 0.475`) show no statistically significant standalone association with churn. A key methodological finding is the **German zero-balance composition confounder**: 48.22% of French and 48.41% of Spanish accounts carry €0 balances compared to 0.00% in Germany; yet even when restricted strictly to funded accounts, Germany continues to churn at 31.38%–33.49%, roughly **1.6–2.0×** the rate of France and Spain. Targeted retention initiatives centered on 3–4 product remediation, mid-career (46–60) engagement, and German deposit-holder stabilization could recover substantial recurring revenue and balance-sheet funding.

---

## 1. Background, Problem Statement, and Objectives

Retail banks operate in an increasingly competitive European environment shaped by digital challengers, open banking, and rate-sensitive deposit switching. While banks routinely monitor headline churn rates, aggregate indicators obscure which customer groups exit, why regional exposure diverges, and whether lost accounts represent low-yield relationships or core funding deposits.

### Core Research Objectives
1. Measure the overall churn rate and deposit balance exposure across the European portfolio.
2. Quantify churn distribution across geographic, demographic, behavioral, and financial segments.
3. Compare regional churn behavior across France, Germany, and Spain while controlling for balance composition.

### Secondary Objectives
4. Evaluate churn concentration among high-value (high-balance and high-salary) customers.
5. Assess engagement (`IsActiveMember`), product holding (`NumOfProducts`), and tenure dynamics.
6. Translate empirical findings into prioritized, actionable retention strategies.

---

## 2. Data Ingestion, Validation & Preparation

The dataset (`European_Bank.csv`, FY 2025 snapshot) underwent automated schema and integrity validation via `analytics.py`:

| Validation Check | Result | Status |
| --- | --- | --- |
| Row / Column Count | 10,000 rows × 14 columns | Pass |
| Temporal Scope (`Year`) | Uniformly `2025` (10,000 rows) | Pass (cross-sectional) |
| Missing / Null Values | 0 across all 14 columns | Pass |
| Exact Duplicate Rows | 0 | Pass |
| Duplicate `CustomerId` | 0 (10,000 unique identifiers) | Pass |
| Binary Consistency (`HasCrCard`, `IsActiveMember`, `Exited`) | Strictly `{0, 1}` | Pass |
| Product Range (`NumOfProducts`) | Integers `{1, 2, 3, 4}` | Pass |
| Categorical Domains | `Geography`: France, Germany, Spain; `Gender`: Female, Male | Pass |
| Numeric Ranges | Age: 18–92 · CreditScore: 350–850 · Tenure: 0–10 · Balance: €0–€250,898.09 · Salary: €11.58–€199,992.48 | Pass |

**Preparation Decisions:**
- **PII Removal:** `Surname` was dropped prior to all analytical aggregations and modeling. `CustomerId` is preserved solely for deduplication and drill-down lookup.
- **Temporal Note:** Because `Year = 2025` for all records, this represents a **single-year cross-sectional snapshot**; longitudinal cohort hazard rates across years cannot be inferred from this file.
- **Derived Composite Metrics:** A min-max weighted **Financial Stability Score** (0–100 scale: 35% Credit Score, 30% Balance, 20% Estimated Salary, 15% Tenure) was constructed alongside tertile tiers (`Lower`, `Moderate`, `High Stability`) to test whether financially stable customers churn less.

---

## 3. Customer Segmentation Framework

| Dimension | Segment Definitions | Rationale |
| --- | --- | --- |
| **Geography** | Germany, France, Spain | Core European retail banking markets |
| **Age Group** | `<30` (18–29), `30–45`, `46–60`, `60+` (61–92) | Life-stage banking needs and wealth accumulation |
| **Credit Score Band** | Low (`<600`), Medium (`600–700`), High (`>700`) | Balanced tertile-like creditworthiness bands (~30% / 39% / 31%) |
| **Tenure Group** | New (`0–2 yrs`), Mid-term (`3–6 yrs`), Long-term (`7–10 yrs`) | Onboarding, mid-life, and mature relationship phases |
| **Balance Segment** | Zero-balance (`€0`), Low-balance (`€1–€120k`), High-balance (`>€120k`) | Separates €0 accounts (36.17%) and splits funded accounts near their median (€119,839.69) |
| **Salary Band** | Low (`<€50k`), Lower-Mid (`€50k–€100k`), Upper-Mid (`€100k–€150k`), High (`>€150k`) | Approximate income quartiles |
| **Product Tier** | 1, 2, 3, and 4 products | Relationship depth and cross-sell saturation |
| **Engagement Status** | Active (`IsActiveMember = 1`), Inactive (`0`) | Behavioral engagement proxy |

---

## 4. Key Performance Indicators (KPIs)

| KPI Name | Formula | Full Portfolio Value |
| --- | --- | --- |
| **Overall Churn Rate** | Exited / Total Customers | **20.37%** (`2,037 / 10,000`) |
| **High-Value Churn Ratio** | High-Balance (`>€120k`) Churn Rate / Overall Churn Rate | **1.18×** (`24.05%` vs. `20.37%`) |
| **Geographic Risk Index** | `(Regional Churn Rate / Portfolio Baseline) × 100` | **Germany: 159.3** · Spain: 81.9 · France: 79.3 |
| **Engagement Drop Indicator** | Inactive Churn Rate − Active Churn Rate (and ratio) | **+12.58 pp** (`26.85%` vs. `14.27%`, **1.88×**) |
| **Deposit Balance at Risk** | Sum of `Balance` among exited accounts (% of total) | **€185.59M** (**24.26%** of €764.86M) |

---

## 5. Exploratory Data Analysis & Statistical Findings

### 5.1 Univariate Driver Ranking (Pearson Chi-Square & Cramér's V)

| Rank | Feature | Chi-Square ($\chi^2$) | df | Cramér's V | p-value | Interpretation |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `NumOfProducts` | 1,503.629 | 3 | **0.3878** | `< 1e-300` | Strongest driver (extreme U-shape) |
| 2 | `AgeGroup` | 1,230.960 | 3 | **0.3509** | `1.41e-266` | Very strong life-stage peak at 46–60 |
| 3 | `Geography` | 301.255 | 2 | **0.1736** | `3.83e-66` | Moderate-strong regional divergence |
| 4 | `IsActiveMember` | 243.760 | 1 | **0.1561** | `5.95e-55` | Clear behavioral protection |
| 5 | `BalanceSegment` | 149.717 | 2 | **0.1224** | `3.09e-33` | Funded accounts churn ~1.7× €0 accounts |
| 6 | `Gender` | 113.449 | 1 | **0.1065** | `1.72e-26` | Persistent female churn gap |
| 7 | `StabilityTier` | 28.501 | 2 | **0.0534** | `6.47e-07` | Higher stability = *higher* churn |
| 8 | `CreditScoreBand` | 5.172 | 2 | 0.0227 | `0.0753` | Not significant at $\alpha = 0.05$ |
| 9 | `TenureGroup` | 2.750 | 2 | 0.0166 | `0.2528` | Not significant |
| 10 | `SalaryBand` | 2.532 | 3 | 0.0159 | `0.4695` | Not significant |
| 11 | `HasCrCard` | 0.509 | 1 | 0.0071 | `0.4754` | Not significant |

### 5.2 Churned vs. Retained Profile Comparison (Welch's t-Test)

| Metric | Churned Mean (Median) | Retained Mean (Median) | Diff (Churned − Retained) | t-stat | p-value |
| --- | --- | --- | --- | --- | --- |
| **Age (years)** | 44.84 (45.0) | 37.41 (36.0) | **+7.43** | +30.419 | `3.06e-203` |
| **Balance (€)** | €91,108.54 (€109,349.29) | €72,745.30 (€92,072.68) | **+€18,363.24** | +12.471 | `1.07e-35` |
| **Financial Stability Score** | 49.11 (49.3) | 47.35 (47.5) | **+1.76** | +5.733 | `9.89e-09` |
| **NumOfProducts** | 1.48 (1.0) | 1.54 (2.0) | **−0.07** | −3.702 | `2.14e-04` |
| **CreditScore** | 645.35 (646.0) | 651.85 (653.0) | −6.50 | −2.635 | `8.42e-03` |
| **Tenure (years)** | 4.93 (5.0) | 5.03 (5.0) | −0.10 | −1.384 | `0.166` |
| **EstimatedSalary (€)** | €101,465.68 (€102,460.84) | €99,738.39 (€99,645.04) | +€1,727.29 | +1.203 | `0.229` |

While `CreditScore` exhibits a statistically detectable mean difference of −6.50 points (`p = 0.0084`), its practical magnitude is negligible (~0.07 SD). By contrast, churned customers are **7.43 years older** and hold **€18,363 (+25.2%) higher average balances** than retained customers.

### 5.3 Segment-Wise Churn Distribution

#### Geography
| Geography | Customers | Share | Churned | Churn % | Churn Share | Risk Index | Churned Deposits | % of Churned Deposits |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **Germany** | 2,509 | 25.09% | 814 | **32.44%** | **39.96%** | **159.3** | **€97.97M** | **52.79%** |
| France | 5,014 | 50.14% | 810 | 16.15% | 39.76% | 79.3 | €57.67M | 31.07% |
| Spain | 2,477 | 24.77% | 413 | 16.67% | 20.27% | 81.9 | €29.95M | 16.14% |

#### Age Group
| Age Group | Customers | Share | Churned | Churn % | Churn Share | Risk Index | Churned Deposits |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `<30` | 1,641 | 16.41% | 124 | 7.56% | 6.09% | 37.1 | €12.45M |
| `30–45` | 6,248 | 62.48% | 956 | 15.30% | **46.93%** | 75.1 | **€87.40M** |
| **`46–60`** | 1,647 | 16.47% | 842 | **51.12%** | 41.34% | **251.0** | €75.17M |
| `60+` | 464 | 4.64% | 115 | 24.78% | 5.65% | 121.7 | €10.57M |

*Operational distinction:* `46–60` carries the highest **risk rate** (51.12%), while `30–45` contributes the largest **volume** of churners (956 accounts, €87.40M) due to its 62.48% portfolio share. Both require dedicated strategies.

#### Product Tier (The Cross-Sell Cliff)
| Product Tier | Customers | Churned | Churn % | Churn Share | Risk Index | Zero-Bal % | Avg Balance |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `1 Product` | 5,084 | 1,409 | 27.71% | **69.17%** | 136.1 | 17.80% | €98,552 |
| **`2 Products`** | 4,590 | 348 | **7.58%** | 17.08% | **37.2** | **56.64%** | €51,879 |
| `3 Products` | 266 | 220 | **82.71%** | 10.80% | **406.0** | 36.84% | €75,458 |
| `4 Products` | 60 | 60 | **100.00%** | 2.95% | **490.9** | 23.33% | €93,733 |

#### Balance Segment & Engagement Status
- **Balance Segment:** Zero-balance `€0` (`n = 3,617`, **13.82%** churn, Risk Index `67.9`) · Low-balance `€1–€120k` (`n = 3,202`, **24.11%** churn, `€75.50M` lost) · High-balance `>€120k` (`n = 3,181`, **24.05%** churn, `€110.08M` lost = **59.32% of all churned deposits**).
- **Engagement:** Inactive (`n = 4,849`, **26.85%** churn, 63.92% of total churn, €118.47M lost) vs. Active (`n = 5,151`, **14.27%** churn, €67.12M lost).
- **Credit Score & Tenure:** Credit score bands remain tightly clustered (`Low <600`: 21.75%, `Medium 600–700`: 19.69%, `High >700`: 19.87%). Tenure bands are similarly flat (`New 0–2 yrs`: 21.15%, `Mid-term 3–6 yrs`: 20.64%, `Long-term 7–10 yrs`: 19.51%), with year 0 peaking marginally at 23.00% and year 7 dipping to 17.22%.

---

## 6. Comparative Demographic & Confounder Analysis

### 6.1 The German Zero-Balance Composition Confounder
In the aggregate dataset, zero-balance accounts make up **48.22%** of France and **48.41%** of Spain, but **0.00% of Germany**. A naive comparison might attribute Germany's elevated churn solely to having no €0 accounts. Controlling for balance segment refutes that hypothesis:

| Geography | Zero-Balance (`€0`) | Low-Balance (`€1–€120k`) | High-Balance (`>€120k`) |
| --- | --- | --- | --- |
| **Germany** | *N/A (0 accounts)* | **33.49%** (`n = 1,266`) | **31.38%** (`n = 1,243`) |
| France | 13.94% (`n = 2,418`) | 16.86% (`n = 1,293`) | 19.57% (`n = 1,303`) |
| Spain | 13.59% (`n = 1,199`) | 20.22% (`n = 643`) | 18.90% (`n = 635`) |

Even within strictly comparable positive-balance segments, Germany churns at **1.60–1.99×** the rate of France and Spain. Thus, Germany reflects a **genuine structural/competitive attrition effect**.

### 6.2 Geography × Age Group & Geography × Gender
- **Geography × Age:** The **German 46–60** cohort reaches **67.33%** churn (vs. 45.79% France, 40.66% Spain). When further filtered to inactive customers (`n = 276`), **German 46–60 Inactive** churns at **80.80%** (`223` exited, `€26.86M` deposits lost).
- **Geography × Gender:** Female customers churn at consistently higher rates across every single market:
  - Germany: **37.55%** Female vs. **27.81%** Male (+9.74 pp)
  - Spain: **21.21%** Female vs. **13.11%** Male (+8.10 pp)
  - France: **20.34%** Female vs. **12.71%** Male (+7.63 pp)
- **Geography × Engagement:** Inactivity lifts churn sharply everywhere: Germany `41.08%` vs. `23.72%`, Spain `23.35%` vs. `10.75%`, France `21.13%` vs. `11.50%`.
- **Financial Stability Paradox:** Higher Financial Stability Tier customers churn at **23.25%** versus **18.08%** in Lower Stability (`p = 6.47e-07`), losing **€95.99M** (vs. €29.66M for Lower Stability). Affluence and creditworthiness do **not** create loyalty.

---

## 7. High-Value Customer Churn & Deposit-at-Risk Analysis

### 7.1 Threshold Sensitivity Analysis
| High-Value Definition | Customers | Churned | Churn % | Ratio vs. Overall | Churned Deposits | % of All Churned Deposits |
| --- | --- | --- | --- | --- | --- | --- |
| `Balance > €100k` | 4,799 | 1,211 | 25.23% | 1.24× | €159.49M | **85.9%** |
| **`Balance > €120k` (Primary)** | 3,181 | 765 | **24.05%** | **1.18×** | **€110.08M** | **59.3%** |
| Top Quartile (`≥ €127.6k`) | 2,500 | 592 | 23.68% | 1.16× | €88.65M | 47.8% |
| `Balance > €150k` | 969 | 224 | 23.12% | 1.13× | €38.05M | 20.5% |

**Balance vs. Salary:** Estimated salary shows virtually flat churn across every balance band (e.g., among `High-balance >€120k` accounts, churn ranges narrowly from `23.06%` to `25.63%` across salary quartiles). Deposit balance—not estimated income—drives financial exposure.

### 7.2 Illustrative Annual Revenue-at-Risk Scenarios
Because the dataset does not include account-level fee schedules or net interest margins (NIM), the table below illustrates annual revenue exposure under explicit sensitivity assumptions applied to the **€185.59M** churned deposit base and **2,037** exited customers:

| Assumed NIM | Annual NIM Risk | Fee Risk (`€120/acct`) | Total Annual Revenue Risk | Recoverable at 20% Churn Reduction |
| --- | --- | --- | --- | --- |
| 1.50% | €2.78M | €0.24M | **€3.03M / yr** | €0.61M / yr (`€37.1M` deposits) |
| **2.00% (Base)** | **€3.71M** | **€0.24M** | **€3.96M / yr** | **€0.79M / yr (`€37.1M` deposits)** |
| 2.50% | €4.64M | €0.24M | **€4.88M / yr** | €0.98M / yr (`€37.1M` deposits) |

### 7.3 Mutually Exclusive Actionable Risk Personas
| Priority Persona | Customers | Churned | Churn % | Share of Churn | Churned Deposits |
| --- | --- | --- | --- | --- | --- |
| 1. Multi-Product Anomaly (`3–4` products) | 326 | 280 | **85.89%** | 13.75% | €24.51M |
| 2. German Senior Inactive (`46+`, Inactive) | 278 | 219 | **78.78%** | 10.75% | €26.37M |
| 3. Senior Inactive (`46+`, Non-German) | 528 | 322 | **60.98%** | 15.81% | €22.32M |
| 4. High-Balance Inactive (`>€120k`) | 1,223 | 230 | 18.81% | 11.29% | **€33.17M** |
| 5. High-Balance Active (`>€120k`) | 1,573 | 237 | 15.07% | 11.63% | **€34.03M** |
| 6. Core Portfolio (Residual) | 6,072 | 749 | 12.34% | 36.77% | €45.18M |

Notice the strategic precision: **the top 3 personas cover only 11.3% of customers (`1,132` accounts) yet drive 40.3% of all churn (`821` exits) and €73.20M of lost deposits.**

---

## 8. Strategic Recommendations

1. **Audit & Remediate 3–4 Product Relationships (Immediate — 0–90 days):** Investigate product bundling friction, fee stacking, and servicing complexity for 3–4 product holders (`85.89%` churn). Pause blind cross-selling past 2 products until root-cause exit surveys and fee audits conclude.
2. **Shift Single-Product Customers Toward the 2-Product Sweet Spot (3–12 months):** Single-product holders represent `69.17%` of all churners (`1,409` exits, `€129.67M` deposits). Design value-led second-product bundles (e.g., fee-waived savings/digital card pairing) targeting funded 1-product accounts.
3. **Launch a Dedicated German Deposit-Retention Taskforce (Immediate):** Germany alone drives `52.79%` of churned deposits (`€97.97M`). Deploy localized competitive rate matching, relationship-manager outreach for `46–60` inactive clients (`80.8%` churn), and digital UX diagnostics.
4. **Deploy Activity-Triggered Early-Warning Interventions (0–6 months):** Convert `IsActiveMember` decline into an automated retention trigger—outreach campaigns before accounts lapse into full inactivity (`1.88×` relative risk).
5. **Close the Gender Retention Gap Across All Markets (6–12 months):** Conduct qualitative feedback and product-fit reviews addressing the persistent `+7.6 to +9.7 pp` higher female churn across France, Germany, and Spain.
6. **Protect High-Value & Mature Segments via Tailored Advisory (Ongoing):** Assign proactive portfolio reviews for `>€120k` accounts and life-stage wealth planning for the `46–60` cohort rather than relying on credit-score or tenure heuristics.

---

## 9. Limitations & Next Steps

- **Cross-Sectional Snapshot (`Year = 2025`):** Longitudinal tracking (multi-year survival curves) is needed to separate seasonal switching from structural attrition.
- **Unobserved Variables:** Interest rate spreads, digital login frequency, complaint history, competitor promotions, and true account-level profitability are absent; linking those tables will substantially refine ROI modeling.
- **Data Provenance Note:** The uniform `€0` balance share in Germany (0.00%) vs. ~48% in France/Spain should be verified with source banking systems to confirm whether it reflects regional account definitions (e.g., current vs. savings ledger consolidation) rather than data-extraction behavior.
- **Next Steps:** Deploy supervised churn propensity scoring (e.g., calibrated gradient boosting / logistic regression with SHAP explanations) alongside randomized retention holdout tests (`A/B` uplift modeling) to measure true incremental saves.
