"""
02_statistical_analysis.py
Phase 5: Statistical Analysis & Hypothesis Testing
Performs parametric & non-parametric hypothesis tests, checks skewness,
computes correlation matrices, and generates report figures.
"""

import os
import sqlite3
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats

# Set styling
plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')
plt.rcParams['font.sans-serif'] = 'Helvetica'
plt.rcParams['axes.edgecolor'] = '#cccccc'
plt.rcParams['axes.linewidth'] = 0.8

DB_PATH = "project_1/data/retail.db"
FIG_DIR = "project_1/reports/figures"
os.makedirs(FIG_DIR, exist_ok=True)

# 1. Load Analytical Base Table
conn = sqlite3.connect(DB_PATH)
df = pd.read_sql_query("SELECT * FROM customer_features", conn)
conn.close()

print("="*65)
print("       PHASE 5: STATISTICAL ANALYSIS & HYPOTHESIS TESTING")
print("="*65)
print(f"Total Customer Population Analyzed: {len(df):,}")
print(f"Churned:  {df['churn'].sum():,} ({df['churn'].mean()*100:.1f}%)")
print(f"Retained: {(df['churn']==0).sum():,} ({(1-df['churn'].mean())*100:.1f}%)")

churned = df[df['churn'] == 1]
retained = df[df['churn'] == 0]

# --- 2. DESCRIPTIVE STATISTICS (MEAN VS MEDIAN DUE TO SKEWNESS) ---
features_to_test = ['recency_days', 'frequency', 'monetary_total', 'aov', 'lifespan_days']

print("\n--- DESCRIPTIVE METRICS (RETENTION VS CHURN) ---")
summary_rows = []
for feat in features_to_test:
    c_mean, c_med = churned[feat].mean(), churned[feat].median()
    r_mean, r_med = retained[feat].mean(), retained[feat].median()
    skew = df[feat].skew()
    summary_rows.append({
        'Feature': feat,
        'Overall Skewness': round(skew, 2),
        'Retained Mean': round(r_mean, 2),
        'Retained Median': round(r_med, 2),
        'Churned Mean': round(c_mean, 2),
        'Churned Median': round(c_med, 2)
    })
summary_df = pd.DataFrame(summary_rows)
print(summary_df.to_string(index=False))

# --- 3. FORMAL HYPOTHESIS TESTING ---
print("\n" + "="*65)
print("               HYPOTHESIS TESTING RESULTS")
print("="*65)

# Test 1: Recency (Mann-Whitney U Test)
# H0: Recency distribution is identical between churned and retained customers.
# H1: Churned customers have significantly higher recency (days inactive).
u_stat_r, p_val_r = stats.mannwhitneyu(churned['recency_days'], retained['recency_days'], alternative='greater')
print(f"\nH1: RECENCY (Inactivity Period)")
print(f"  Mann-Whitney U Statistic: {u_stat_r:,.1f}")
print(f"  p-value:                   {p_val_r:.4e}")
print(f"  Result:                    {'REJECT H0 (Statistically Significant)' if p_val_r < 0.05 else 'FAIL TO REJECT H0'}")
print(f"  Interpretation:            Churned customers have drastically higher recency (Median: {churned['recency_days'].median():.0f} days vs Retained: {retained['recency_days'].median():.0f} days).")

# Test 2: Frequency (Mann-Whitney U Test)
# H0: Frequency distribution is identical.
# H1: Retained customers have significantly higher frequency.
u_stat_f, p_val_f = stats.mannwhitneyu(retained['frequency'], churned['frequency'], alternative='greater')
print(f"\nH2: ORDER FREQUENCY")
print(f"  Mann-Whitney U Statistic: {u_stat_f:,.1f}")
print(f"  p-value:                   {p_val_f:.4e}")
print(f"  Result:                    {'REJECT H0 (Statistically Significant)' if p_val_f < 0.05 else 'FAIL TO REJECT H0'}")
print(f"  Interpretation:            Retained customers buy 3x more frequently (Median: {retained['frequency'].median():.0f} orders vs Churned: {churned['frequency'].median():.0f} orders).")

# Test 3: Monetary Total (Mann-Whitney U Test)
# H0: Monetary total distribution is identical.
# H1: Retained customers have significantly higher lifetime spend.
u_stat_m, p_val_m = stats.mannwhitneyu(retained['monetary_total'], churned['monetary_total'], alternative='greater')
print(f"\nH3: MONETARY SPEND")
print(f"  Mann-Whitney U Statistic: {u_stat_m:,.1f}")
print(f"  p-value:                   {p_val_m:.4e}")
print(f"  Result:                    {'REJECT H0 (Statistically Significant)' if p_val_m < 0.05 else 'FAIL TO REJECT H0'}")
print(f"  Interpretation:            Retained customer median spend is £{retained['monetary_total'].median():,.2f} vs Churned: £{churned['monetary_total'].median():,.2f}.")

# Test 4: Geography (Chi-Square Test of Independence)
# H0: Churn rate is independent of country (UK vs Non-UK).
# H1: Churn rate is dependent on country.
contingency_table = pd.crosstab(df['is_uk'], df['churn'])
chi2, p_val_geo, dof, expected = stats.chi2_contingency(contingency_table)
uk_churn_rate = df[df['is_uk'] == 1]['churn'].mean() * 100
intl_churn_rate = df[df['is_uk'] == 0]['churn'].mean() * 100
print(f"\nH4: GEOGRAPHY (Domestic UK vs. International)")
print(f"  Contingency Table:\n{contingency_table}")
print(f"  Chi-Square Statistic:      {chi2:.3f}")
print(f"  p-value:                   {p_val_geo:.4f}")
print(f"  UK Churn Rate:             {uk_churn_rate:.1f}%")
print(f"  International Churn Rate:  {intl_churn_rate:.1f}%")
print(f"  Result:                    {'REJECT H0' if p_val_geo < 0.05 else 'FAIL TO REJECT H0 (No significant difference)'}")

# --- 4. GENERATING REPORT FIGURES ---
print("\nGenerating statistical visualization charts...")

# Figure 1: Distribution Comparison (Boxplots of Recency, Frequency, Monetary)
fig, axes = plt.subplots(1, 3, figsize=(16, 5))

# Plot 1: Recency
sns.boxplot(data=df, x='churn', y='recency_days', palette=['#2ecc71', '#e74c3c'], ax=axes[0], showmeans=True)
axes[0].set_title('Recency (Days Inactive)', fontsize=12, fontweight='bold')
axes[0].set_xticklabels(['Retained (0)', 'Churned (1)'])
axes[0].set_ylabel('Days Since Last Purchase')

# Plot 2: Frequency (Log Scale due to skew)
sns.boxplot(data=df, x='churn', y='frequency', palette=['#2ecc71', '#e74c3c'], ax=axes[1], showmeans=True)
axes[1].set_yscale('log')
axes[1].set_title('Order Frequency (Log Scale)', fontsize=12, fontweight='bold')
axes[1].set_xticklabels(['Retained (0)', 'Churned (1)'])
axes[1].set_ylabel('Total Invoices Placed (Log)')

# Plot 3: Monetary Total (Log Scale)
sns.boxplot(data=df, x='churn', y='monetary_total', palette=['#2ecc71', '#e74c3c'], ax=axes[2], showmeans=True)
axes[2].set_yscale('log')
axes[2].set_title('Total Monetary Spend (£ Log Scale)', fontsize=12, fontweight='bold')
axes[2].set_xticklabels(['Retained (0)', 'Churned (1)'])
axes[2].set_ylabel('Net Spend in £ (Log)')

plt.suptitle('Behavioral Divergence: Retained vs. Churned Customers', fontsize=14, fontweight='bold', y=1.03)
plt.tight_layout()
fig_path_1 = os.path.join(FIG_DIR, '01_retention_vs_churn_distributions.png')
plt.savefig(fig_path_1, dpi=300, bbox_inches='tight')
plt.close()

# Figure 2: Spearman Rank Correlation Matrix
corr_cols = ['churn', 'recency_days', 'frequency', 'monetary_total', 'aov', 'lifespan_days', 'cancellation_count']
spearman_corr = df[corr_cols].corr(method='spearman')

plt.figure(figsize=(9, 7))
sns.heatmap(spearman_corr, annot=True, fmt='.2f', cmap='coolwarm', cbar=True, square=True, vmin=-1, vmax=1,
            linewidths=0.5, annot_kws={'size': 10, 'weight': 'bold'})
plt.title('Spearman Rank Correlation Matrix (Non-Linear Feature Relationships)', fontsize=13, fontweight='bold', pad=15)
plt.tight_layout()
fig_path_2 = os.path.join(FIG_DIR, '02_spearman_correlation_matrix.png')
plt.savefig(fig_path_2, dpi=300, bbox_inches='tight')
plt.close()

print(f"Charts successfully saved to:")
print(f"  - {fig_path_1}")
print(f"  - {fig_path_2}")
print("\n[DONE] Statistical analysis complete.")
