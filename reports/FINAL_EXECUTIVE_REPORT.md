# Executive Memorandum: Data-Driven Customer Retention & Churn Optimization
**To:** Chief Commercial Officer (CCO), VP of Growth, Chief Financial Officer (CFO)  
**From:** Lead Business Analytics Associate (MSBA)  
**Date:** November 2026  
**Subject:** Non-Contractual Customer Churn Diagnosis, RFM Segmentation, & Prescriptive Retention Playbook  

---

## 1. Executive Summary

An audit of 1,067,371 transactions across 5,249 active customer accounts over a 24-month horizon revealed severe revenue vulnerability governed by an extreme power-law distribution. 

### Key High-Level Findings:
1. **The 80/20 Reality:** The top 20% of customers generate **77.26% of all commercial revenue**. The top 10% (588 wholesale accounts) alone account for **63.93% (£11.34M)**.
2. **The Leaky Bucket:** Cohort analysis shows that **75% to 85% of newly acquired accounts fail to return after Month 1**. 
3. **The Hidden Revenue Drain:** **£3.15M in historical revenue** is currently concentrated in the **"At-Risk High-Value" segment (1,548 accounts)** whose median purchase inactivity has stretched to 174 days, carrying a 52.0% churn probability.
4. **Prescriptive Value Optimization:** Transitioning from the industry-standard `0.50` probability cutoff to an **empirically optimized cutoff ($T = 0.19$)** yields an immediate **+13.4% uplift in net retention profit (+£4,620 per campaign cycle on the test cohort alone)** by accounting for the 20:1 asymmetry between customer margin saved (£400) and retention offer cost (£20).

---

## 2. Business Problem & Financial Context

In non-contractual e-commerce, customers do not submit cancellation requests; they quietly lapse into inactivity. Prior marketing initiatives treated churn as an undifferentiated binary event, sending generic promotional emails regardless of account value. 

### Core Commercial Dilemma:
* **Over-spending on low-value churners:** Targeting a customer whose lifetime value is £100 with a £25 voucher erodes margin.
* **Under-protecting high-value whales:** Failing to intervene on a wholesale account that spends £15,000 annually results in permanent enterprise revenue loss.

---

## 3. Data Architecture & Methodological Rigor

To prevent the common pitfall of **data leakage**, we established a strict chronological boundary:
* **Observation Window (Past Behavior):** December 1, 2009 to August 31, 2011 (21 months). Used exclusively to calculate behavioral predictors (Recency, Frequency, Monetary spend, AOV, Lifespan, and Return rates).
* **Prediction Holdout Window (Future Truth):** September 1, 2011 to December 9, 2011 (~100 days). An account was labeled **`Churn = 1`** if and only if they made zero purchases during this subsequent window.

### Resulting Analytical Base Table (ABT):
* Total Accounts Analyzed: **5,249**
* Target Balance: **55.3% Churned (2,905)** vs. **44.7% Retained (2,344)**.

---

## 4. Formal Statistical Hypothesis Testing

Prior to modeling, four core commercial hypotheses were subjected to non-parametric and contingency testing:

| Hypothesis | Test Applied | Metric Comparison (Medians) | $p$-value | Strategic Conclusion |
| :--- | :--- | :--- | :---: | :--- |
| **$H_1$: Inactivity (Recency)** | Mann-Whitney U | Retained: **70 days**<br/>Churned: **281 days** | $2.6 \times 10^{-244}$ | **Reject $H_0$:** The 90-day threshold is the critical inflection point where churn hazard escalates exponentially. |
| **$H_2$: Order Frequency** | Mann-Whitney U | Retained: **5 orders**<br/>Churned: **2 orders** | $1.0 \times 10^{-220}$ | **Reject $H_0$:** Customers crossing the **3-order mark** transition from opportunistic shoppers into habitual accounts. |
| **$H_3$: Monetary Contribution** | Mann-Whitney U | Retained: **£1,634.01**<br/>Churned: **£478.53** | $1.5 \times 10^{-203}$ | **Reject $H_0$:** Retained accounts generate **3.4x higher median cash contribution**. |
| **$H_4$: Geographic Origin** | Chi-Square ($\chi^2$) | UK: **55.6%**<br/>Intl: **52.6%** | **$0.2323$** ($> 0.05$) | **Fail to Reject $H_0$:** Cross-border shipping or international friction is **not** a root cause of churn. Retention campaigns should not discriminate by territory. |

---

## 5. Machine Learning Evaluation & Drivers

Three candidate models were evaluated on an isolated 20% stratified test set:
* **Random Forest Classifier:** **$\text{ROC-AUC} = 0.8236$**
* **HistGradientBoosting:** $\text{ROC-AUC} = 0.8178$
* **Logistic Regression (Baseline):** $\text{ROC-AUC} = 0.8171$

### Primary Churn Drivers (Relative Importance):
1. **Recency ($31.88\%$):** Days elapsed since the last commercial transaction.
2. **Order Frequency ($14.64\%$):** Cumulative distinct invoice count.
3. **Active Months ($13.54\%$):** Number of distinct calendar months with purchase activity.
4. **Monetary Spend ($11.36\%$):** Net revenue generated.
5. **Total Units Purchased ($10.19\%$):** Physical inventory volume moved.

---

## 6. RFM Segmentation: The 4 Commercial Personas

K-Means clustering on scaled logarithmic RFM vectors partitioned the customer portfolio into four actionable operating tiers:

```
[ Champions & VIP Wholesalers ]  --> 16.5% of accounts | 68.0% of revenue (£9.58M) | Churn: 13.8%
[ At-Risk High-Value ]           --> 29.5% of accounts | 22.4% of revenue (£3.15M) | Churn: 52.0%
[ Active Loyal Core ]            --> 14.3% of accounts |  4.4% of revenue (£0.62M) | Churn: 42.9%
[ Hibernating / One-Time Buyers ]--> 39.6% of accounts |  5.1% of revenue (£0.72M) | Churn: 79.6%
```

---

## 7. Actionable Retention Playbook & Prescriptive Recommendations

| Tier | Target Persona | Operational Playbook | Channel & Economic Incentive |
| :---: | :--- | :--- | :--- |
| **Tier 1** | **At-Risk High-Value Wholesalers** *(1,548 accounts, £3.15M at risk)* | **Immediate White-Glove Concierge:** Assign dedicated B2B account managers to conduct direct phone interviews regarding supply quality, catalog gaps, or fulfillment delays. | Phone / Direct B2B Outreach. Offer 15% wholesale credit on the next re-order exceeding £1,000. |
| **Tier 2** | **Active Loyal Core** *(753 accounts)* | **Habituation & Volume Incentive:** Goal is pushing them from 3 orders to 5+ orders to enter the VIP tier. | Automated triggered email series featuring volume tier discounts (e.g., "Spend £500, save £75"). |
| **Tier 3** | **Champions & VIPs** *(867 accounts)* | **Exclusivity & Lock-In:** Churn is low (13.8%), but a single loss is catastrophic. Prevent poaching by competitors. | Early access to seasonal inventory 2 weeks prior to public release; dedicated logistics SLA. |
| **Tier 4** | **Hibernating / One-Time Buyers** *(2,081 accounts)* | **Zero-Margin Burn:** Do not issue high-cost coupons. Automated re-engagement drip campaigns only. | Low-cost programmatic marketing (automated seasonal catalog email). Accept standard attrition. |

---

## 8. Financial ROI & Prescriptive Sensitivity Analysis

Using the Prescriptive Decision Simulator with calibrated retail parameters:
* **Cost of Retention Intervention:** £20.00
* **Customer Gross Margin Preserved:** £400.00
* **Win-back / Save Rate:** 25.0%

### Comparative Economic Performance:
* **Standard Model Cutoff ($T = 0.50$):**
  * Accounts Targeted: 57.8% of portfolio
  * Campaign Cost: £12,140
  * Net Retention Profit: **£34,360**
* **Empirical Value Cutoff ($T = 0.19$):**
  * Accounts Targeted: 83.9% of portfolio
  * Campaign Cost: £17,620
  * Net Retention Profit: **£38,980**
  * **Net Financial Uplift:** **+£4,620 (+13.4% profit increase)**

---

## 9. Next Steps & Implementation Roadmap

1. **Week 1–2:** Deploy the top 15 "At-Risk High-Value" account list to commercial account managers for pilot outreach.
2. **Week 3–4:** Integrate the automated scoring pipeline (`customer_churn_scored.csv`) into the CRM to flag accounts whenever `recency_days` crosses 90 days.
3. **Quarterly:** Re-calibrate the probability threshold $T^*$ against changing voucher costs and redemption rates.
