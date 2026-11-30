# Predictive Churn & Prescriptive Retention Optimization
### Non-Contractual Retail Analytics Engine on 1.07M Transactional Events

[![Live Case Study](https://img.shields.io/badge/Live_Case_Study-msba--2026--2027.web.app-000000?style=for-the-badge&logo=google-chrome&logoColor=white)](https://msba-2026-2027.web.app/projects/predictive-churn-retention-optimization)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9+-000000?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Scikit-Learn](https://img.shields.io/badge/Scikit--Learn-1.6+-000000?style=for-the-badge&logo=scikit-learn&logoColor=white)](https://scikit-learn.org/)
[![SQLite3](https://img.shields.io/badge/SQLite3-Indexed_DB-000000?style=for-the-badge&logo=sqlite&logoColor=white)](https://www.sqlite.org/)
[![Model Performance](https://img.shields.io/badge/ROC--AUC-0.8236-000000?style=for-the-badge)](https://github.com/)
[![Prescriptive Uplift](https://img.shields.io/badge/Profit_Uplift-+13.4%25-000000?style=for-the-badge)](https://github.com/)

> 🔗 **Interactive Web App & Full Case Study:**  
> **[https://msba-2026-2027.web.app/projects/predictive-churn-retention-optimization](https://msba-2026-2027.web.app/projects/predictive-churn-retention-optimization)**

---

### GitHub Topic Tags
> `business-analytics` • `churn-prediction` • `rfm-segmentation` • `prescriptive-analytics` • `decision-optimization` • `cohort-analysis` • `statistical-hypothesis-testing` • `machine-learning` • `customer-lifetime-value` • `python` • `sql`

---

## Executive Summary & Stat Strip

An end-to-end Master of Science in Business Analytics (MSBA) decision engine built on **1,067,371 transaction records** spanning 24 months (Dec 2009 – Dec 2011). The engine diagnoses silent customer lapse, isolates **£3.15M in at-risk enterprise accounts**, and optimizes campaign profitability via prescriptive cost-benefit modeling.

```
┌─────────────────────────┬─────────────────────────┬─────────────────────────┬─────────────────────────┐
│       1,067,371         │         77.26%          │        0.8236           │        +13.4%           │
│  Transactions Audited   │   Pareto Concentration  │   ROC-AUC Discrimination│ Retention Profit Uplift │
│   24-Month Event Log    │   Top 20% Customer Base │   Random Forest Model   │  Optimal Cutoff T=0.19  │
└─────────────────────────┴─────────────────────────┴─────────────────────────┴─────────────────────────┘
```

---

## 1. The Commercial Dilemma (Why Non-Contractual Churn is Hard)

In contractual business models (e.g., Netflix, SaaS), customers explicitly click a *"Cancel Subscription"* button. 

In **non-contractual e-commerce and wholesale retail**, customers never declare their departure; **they simply lapse into silence**.
* **The Whale Vulnerability:** The top 10% of accounts generate **63.93% (£11.34M)** of total commercial revenue. If even a handful of high-value wholesale accounts lapse, the revenue loss is catastrophic.
* **The Blanket Discount Trap:** Offering broad £20 discount vouchers to £100 lifetime-value shoppers destroys 20% of account margin, while high-value accounts slipping past 90+ days of inactivity receive zero proactive outreach.

---

## 2. End-to-End Analytics Architecture

```mermaid
flowchart TD
    A["Raw Transactional Ledger<br/>(1,067,371 rows, 2009–2011)"] --> B["Data Auditing & Cleaning<br/>(Netting Cancellations, Handling Guests)"]
    B --> C["Strict Chronological Split (No Data Leakage)<br/>Observation: Dec 2009–Aug 2011 | Holdout: Sep–Dec 2011"]
    C --> D["Analytical Base Table (ABT)<br/>(5,249 Customer Feature Vectors)"]
    D --> E["Statistical Hypothesis Testing<br/>(Mann-Whitney U & Chi-Square Tests)"]
    D --> F["RFM K-Means Segmentation<br/>(4 Value-Driven Personas)"]
    D --> G["Supervised ML Churn Modeling<br/>(Random Forest, HistGB, Logistic Regression)"]
    G --> H["Prescriptive Cost-Benefit Optimization<br/>(Maximizing Net Profit vs. Probability Threshold T)"]
    H --> I["Minimalist B&W Executive Cockpit<br/>(Interactive Simulation Server)"]
```

---

## 3. Strict Chronological Split (Zero Data Leakage)

To avoid the critical trap of **future lookahead bias**, all predictors were computed strictly within an **Observation Window**, while customer churn truth was evaluated exclusively in a forward **Prediction Window**:

```
|<------------------ OBSERVATION WINDOW (Past 21 Months) ------------------>|<------ PREDICTION HOLDOUT ------>|
Dec 1, 2009                                                         Aug 31, 2011                           Dec 9, 2011
[   Compute RFM, AOV, Lifespan, Active Months, & Cancellation Rates         ] [ Target Label: Churn = 1 (0 orders) ]
```

* **Target Population:** 5,249 accounts active during the observation period.
* **Target Balance:** **55.3% Churned (2,905 accounts)** vs. **44.7% Retained (2,344 accounts)**.

---

## 4. Production SQL Highlights

The complete SQL scripts are available in the [`project_1/sql/`](sql/) directory:

1. **Cohort Retention Matrix ([`03_cohort_retention_matrix.sql`](sql/03_cohort_retention_matrix.sql)):** Tracks month-over-month retention curves via CTEs and index math. Proves an immediate **75%–85% drop-off in Month 1**, stabilizing to a loyal 15%–25% core.
2. **Decile Revenue Concentration ([`02_customer_revenue_concentration_pareto.sql`](sql/02_customer_revenue_concentration_pareto.sql)):** Uses `NTILE(10) OVER (ORDER BY total_spend DESC)` to prove the Pareto 80/20 power law.
3. **Analytical Base Table ([`04_rfm_customer_features.sql`](sql/04_rfm_customer_features.sql)):** Rolls up 1M+ rows into 15 customer features using `LEFT JOIN` and `COALESCE` to preserve zero-return accounts.

---

## 5. Formal Statistical Hypothesis Testing

Because transactional retail metrics exhibit extreme positive skewness (`monetary_total` skew = **24.06**), non-parametric rank-sum tests were conducted:

| Hypothesis | Test Applied | Metric Comparison (Medians) | $p$-value | Strategic Conclusion |
| :--- | :--- | :--- | :---: | :--- |
| **$H_1$: Inactivity (Recency)** | Mann-Whitney U | Retained: **70 days**<br/>Churned: **281 days** | $2.6 \times 10^{-244}$ | **Reject $H_0$:** The 90-day mark is the critical cliff where churn hazard escalates. |
| **$H_2$: Order Frequency** | Mann-Whitney U | Retained: **5 orders**<br/>Churned: **2 orders** | $1.0 \times 10^{-220}$ | **Reject $H_0$:** Crossing the 3-order threshold creates habitual retention stickiness. |
| **$H_3$: Monetary Contribution**| Mann-Whitney U | Retained: **£1,634.01**<br/>Churned: **£478.53** | $1.5 \times 10^{-203}$ | **Reject $H_0$:** Retained accounts generate **3.4x higher median lifetime value**. |
| **$H_4$: Geographic Origin** | Chi-Square ($\chi^2$) | UK: **55.6%**<br/>Intl: **52.6%** | **$0.2323$** ($> 0.05$) | **Fail to Reject $H_0$:** Cross-border delivery friction does not drive churn; retention is engagement-driven. |

---

## 6. RFM Persona Segmentation & Cancellation Dynamics

K-Means clustering on logarithmic RFM vectors identified 4 actionable customer tiers:

| Persona Tier | % Accounts | Median Spend | Revenue Contribution | Churn Rate | Strategic Mandate |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Champions & VIP Wholesalers** | 16.5% | **£5,417** | **£9.58M (68.0%)** | **13.8%** | **White-Glove:** Dedicated account reps, priority logistics. |
| **At-Risk High-Value** | 29.5% | **£1,509** | **£3.15M (22.4%)** | **52.0%** | **Primary Recovery Target:** £3.15M at risk. Proactive calls + 15% re-order credit. |
| **Active Loyal Core** | 14.3% | **£649** | **£623k (4.4%)** | **42.9%** | **Volume Progression:** Bundle discounts to cross 5-order threshold. |
| **Hibernating / One-Time Buyers** | 39.6% | **£297** | **£720k (5.1%)** | **79.6%** | **Zero Margin Burn:** Programmatic automated emails only. |

### Counter-Intuitive Discovery: Cancellations $\neq$ Churn ($r = -0.28$)
Analysis of cancellation patterns revealed that VIP Wholesalers have an **83.9% cancellation/adjustment rate** (averaging 5.2 cancelled invoices) compared to only **19.2%** for Hibernating shoppers. In wholesale B2B, cancellations represent routine inventory and invoice adjustments, not relationship dissatisfaction.

---

## 7. Machine Learning Benchmark & Feature Drivers

Three classifiers were evaluated on an isolated 20% stratified test set:

```
┌──────────────────────────────────────┬──────────────────────┬──────────────────────┐
│ Model Architecture                   │ Holdout ROC-AUC      │ Model Status         │
├──────────────────────────────────────┼──────────────────────┼──────────────────────┤
│ 1. Random Forest Classifier          │ 0.8236               │ SELECTED (Best)      │
│ 2. HistGradientBoostingClassifier    │ 0.8178               │ Strong Non-Linear    │
│ 3. Logistic Regression (Baseline)    │ 0.8171               │ Calibrated Baseline  │
└──────────────────────────────────────┴──────────────────────┴──────────────────────┘
```

### Top Churn Predictors (Random Forest Importance):
1. **Recency ($31.88\%$):** Days inactive before cutoff.
2. **Order Frequency ($14.64\%$):** Cumulative distinct orders.
3. **Active Months ($13.54\%$):** Long-term consistency.
4. **Monetary Total ($11.36\%$):** Historical customer value.
5. **Total Units ($10.19\%$):** Physical volume purchased.

---

## 8. Prescriptive Decision Modeling (The +13.4% Profit Uplift)

Standard machine learning defaults to an arbitrary `0.50` probability cutoff. In commercial practice, **the cost of missing a churner is 20x higher than the cost of a false alarm**.

Using the Expected Value Framework:
$$\text{Expected Net Profit} = \sum_{i \in \text{Targeted}} \left( P(\text{Churn}_i) \cdot \rho \cdot V_{\text{margin}} - C_{\text{offer}} \right)$$

* **Offer Cost ($C_{\text{offer}}$):** £20.00
* **Margin Preserved ($V_{\text{margin}}$):** £400.00
* **Save Rate ($\rho$):** 25.0%

```
┌─────────────────────────────────┬───────────────────┬───────────────────┐
│ Metric                          │ Default (T = 0.50)│ Optimal (T = 0.19)│
├─────────────────────────────────┼───────────────────┼───────────────────┤
│ Accounts Contacted              │ 607 (57.8%)       │ 881 (83.9%)       │
│ Churn Recall                    │ 80.0%             │ 97.4%             │
│ Campaign Budget Required        │ £12,140           │ £17,620           │
│ Gross Margin Saved              │ £46,500           │ £56,600           │
│ Net Campaign Profit             │ £34,360           │ £38,980           │
│ PROFIT UPLIFT OVER DEFAULT      │ Baseline          │ +£4,620 (+13.4%)  │
└─────────────────────────────────┴───────────────────┴───────────────────┘
```

---

## 9. Minimalist B&W Executive Simulator

The project includes an interactive web decision dashboard built with Flask and Chart.js featuring dynamic parameter sliders:
* Adjust retention voucher cost (£5–£60)
* Adjust customer value preserved (£100–£800)
* Adjust campaign save rate (5%–50%)
* Adjust probability threshold cutoff ($T \in [0.05, 0.85]$) to dynamically recalculate the profit frontier.

### Local Quickstart:
```bash
# 1. Clone repository
git clone https://github.com/your-username/predictive-churn-retention-optimization.git
cd predictive-churn-retention-optimization

# 2. Launch interactive simulator
python3 project_1/dashboard/app.py

# 3. Open browser at:
# http://127.0.0.1:5050
```

---

## Repository Structure

```text
├── project_1/
│   ├── data/
│   │   ├── raw/                  <- Raw dataset (online_retail_II.xlsx)
│   │   └── processed/            <- Analytical Base Table & Scored Customer Features
│   ├── sql/                      <- Production SQL Scripts
│   │   ├── 01_monthly_commercial_health.sql
│   │   ├── 02_customer_revenue_concentration_pareto.sql
│   │   ├── 03_cohort_retention_matrix.sql
│   │   └── 04_rfm_customer_features.sql
│   ├── notebooks/                <- Python Analysis & Pipeline
│   │   ├── 01_ingest_and_audit.py
│   │   ├── 02_statistical_analysis.py
│   │   └── 03_segmentation_and_ml_modeling.py
│   ├── dashboard/                <- Minimalist B&W Executive Simulator
│   │   ├── app.py
│   │   └── templates/index.html
│   └── reports/
│       ├── figures/              <- Publication-Quality Charts (ROC, Importances, Skew)
│       └── FINAL_EXECUTIVE_REPORT.md
└── README.md
```

---

## Author & Contact
* **Author:** Shanmukha Vardhan
* **Program:** Master of Science in Business Analytics (MSBA)
* **Specialization:** Customer Analytics, Prescriptive Economics, Predictive Modeling
* **Portfolio:** [Live Case Study](https://msba-2026-2027.web.app/projects/predictive-churn-retention-optimization)
