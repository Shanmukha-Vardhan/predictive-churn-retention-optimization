"""
03_segmentation_and_ml_modeling.py
Phase 6: Python Analysis, RFM Segmentation, Machine Learning & Threshold Optimization
1. RFM K-Means Segmentation & Persona Profiling
2. Supervised Churn Modeling (Logistic Regression, Random Forest, Gradient Boosting)
3. Feature Importance & Interpretability
4. Prescriptive Analytics: Cost-Benefit Threshold Optimization for Retention ROI
5. Export Scored Dataset for Power BI Dashboard
"""

import os
import sqlite3
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, HistGradientBoostingClassifier
from sklearn.metrics import (
    roc_auc_score, roc_curve, precision_recall_curve,
    classification_report, confusion_matrix, brier_score_loss
)

# Visual styling
plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')
FIG_DIR = "project_1/reports/figures"
os.makedirs(FIG_DIR, exist_ok=True)

# 1. Load Data
conn = sqlite3.connect("project_1/data/retail.db")
df = pd.read_sql_query("SELECT * FROM customer_features", conn)
conn.close()

print("="*70)
print("       PHASE 6: RFM SEGMENTATION & PREDICTIVE CHURN MODELING")
print("="*70)

# =====================================================================
# PART A: RFM SEGMENTATION & BEHAVIORAL CLUSTERING
# =====================================================================
print("\n--- PART A: RFM SEGMENTATION (K-MEANS CLUSTERING) ---")

# We use log1p transformation on R, F, M to manage extreme power-law skewness
rfm_features = ['recency_days', 'frequency', 'monetary_total']
rfm_log = np.log1p(df[rfm_features])

scaler = StandardScaler()
rfm_scaled = scaler.fit_transform(rfm_log)

# Optimal 4-cluster segmentation
kmeans = KMeans(n_clusters=4, random_state=42, n_init=10)
df['cluster'] = kmeans.fit_predict(rfm_scaled)

# Assign actionable business persona names based on median R, F, M
cluster_profile = df.groupby('cluster').agg(
    customer_count=('customer_id', 'count'),
    median_recency=('recency_days', 'median'),
    median_frequency=('frequency', 'median'),
    median_monetary=('monetary_total', 'median'),
    mean_churn_rate=('churn', 'mean'),
    total_revenue=('monetary_total', 'sum')
).reset_index()

# Dynamic persona mapping based on profile
def assign_persona(row):
    if row['median_recency'] <= 75 and row['median_monetary'] >= 2000:
        return 'Champions & VIP Wholesalers'
    elif row['median_recency'] <= 90 and row['median_frequency'] >= 3:
        return 'Active Loyal Core'
    elif row['median_recency'] > 150 and row['median_monetary'] >= 1000:
        return 'At-Risk High-Value'
    else:
        return 'Hibernating / One-Time Buyers'

# Label clusters
cluster_profile['persona'] = cluster_profile.apply(assign_persona, axis=1)
persona_dict = dict(zip(cluster_profile['cluster'], cluster_profile['persona']))
df['segment'] = df['cluster'].map(persona_dict)

print("\nCustomer Segment Summary Table:")
segment_summary = df.groupby('segment').agg(
    Customers=('customer_id', 'count'),
    Pct_Customers=('customer_id', lambda x: round(len(x)*100.0/len(df), 1)),
    Median_Recency_Days=('recency_days', 'median'),
    Median_Orders=('frequency', 'median'),
    Median_Spend=('monetary_total', 'median'),
    Total_Revenue=('monetary_total', 'sum'),
    Pct_Revenue=('monetary_total', lambda x: round(x.sum()*100.0/df['monetary_total'].sum(), 1)),
    Churn_Rate_Pct=('churn', lambda x: round(x.mean()*100, 1))
).reset_index()
print(segment_summary.to_string(index=False))

# =====================================================================
# PART B: MACHINE LEARNING CHURN MODELING
# =====================================================================
print("\n--- PART B: MACHINE LEARNING CHURN PREDICTION ---")

feature_cols = [
    'recency_days', 'frequency', 'monetary_total', 'total_units',
    'aov', 'avg_items_per_order', 'lifespan_days', 'active_months_count',
    'cancellation_count', 'total_returned_units', 'total_refunded_amount', 'is_uk'
]

X = df[feature_cols].copy()
y = df['churn'].copy()

# Stratified Train/Test split (80/20)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.20, random_state=42, stratify=y
)

# Standardize numerical features for Logistic Regression
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

# Model 1: Logistic Regression (Interpretable Baseline)
log_reg = LogisticRegression(max_iter=1000, random_state=42)
log_reg.fit(X_train_scaled, y_train)
y_pred_prob_lr = log_reg.predict_proba(X_test_scaled)[:, 1]
auc_lr = roc_auc_score(y_test, y_pred_prob_lr)

# Model 2: Random Forest Classifier
rf_model = RandomForestClassifier(n_estimators=200, max_depth=6, min_samples_leaf=10, random_state=42, n_jobs=-1)
rf_model.fit(X_train, y_train)
y_pred_prob_rf = rf_model.predict_proba(X_test)[:, 1]
auc_rf = roc_auc_score(y_test, y_pred_prob_rf)

# Model 3: Gradient Boosting (Histogram-based)
gb_model = HistGradientBoostingClassifier(max_iter=150, max_depth=5, min_samples_leaf=15, random_state=42)
gb_model.fit(X_train, y_train)
y_pred_prob_gb = gb_model.predict_proba(X_test)[:, 1]
auc_gb = roc_auc_score(y_test, y_pred_prob_gb)

print("\nModel Performance Comparison (ROC-AUC on 20% Holdout Test Set):")
print(f"  1. Logistic Regression:      AUC = {auc_lr:.4f}")
print(f"  2. Random Forest:            AUC = {auc_rf:.4f}")
print(f"  3. Gradient Boosting:        AUC = {auc_gb:.4f}")

# Best performing model selected for deployment
best_model = gb_model
df['churn_probability'] = gb_model.predict_proba(X)[:, 1]

# Feature Importances from Random Forest
importances = pd.Series(rf_model.feature_importances_, index=feature_cols).sort_values(ascending=False)
print("\nTop Predictive Features of Customer Churn (Random Forest Importance):")
for feat, imp in importances.items():
    print(f"  - {feat:25s}: {imp*100:5.2f}%")

# =====================================================================
# PART C: PRESCRIPTIVE ANALYTICS — FINANCIAL THRESHOLD OPTIMIZATION
# =====================================================================
print("\n" + "="*70)
print("       PART C: PRESCRIPTIVE COST-BENEFIT THRESHOLD OPTIMIZATION")
print("="*70)
"""
Financial Business Assumptions:
- Average retained customer margin preserved: £400
- Cost of targeted retention campaign (discount voucher / marketing): £20
- Redemption / Save Success Rate: 25% of contacted churners are saved
"""
MARGIN_PRESERVED = 400.0
CAMPAIGN_COST = 20.0
SUCCESS_RATE = 0.25

thresholds = np.linspace(0.10, 0.90, 81)
roi_results = []

for t in thresholds:
    # Model decision rule: Contact if P(Churn) >= t
    contacted = (y_pred_prob_gb >= t)
    
    # Outcomes on test set
    tp = np.sum((contacted == 1) & (y_test == 1)) # Contacted and would have churned
    fp = np.sum((contacted == 1) & (y_test == 0)) # Contacted but would have stayed anyway (wasted offer)
    fn = np.sum((contacted == 0) & (y_test == 1)) # Missed churner
    tn = np.sum((contacted == 0) & (y_test == 0)) # Retained customer left in peace
    
    # Financial Calculation
    total_campaign_cost = (tp + fp) * CAMPAIGN_COST
    customers_saved = tp * SUCCESS_RATE
    gross_value_saved = customers_saved * MARGIN_PRESERVED
    net_profit = gross_value_saved - total_campaign_cost
    
    roi_results.append({
        'threshold': t,
        'contacted_pct': (tp + fp) / len(y_test) * 100,
        'true_positives': tp,
        'false_positives': fp,
        'campaign_cost': total_campaign_cost,
        'gross_value_saved': gross_value_saved,
        'net_profit': net_profit
    })

roi_df = pd.DataFrame(roi_results)
optimal_idx = roi_df['net_profit'].idxmax()
opt_row = roi_df.loc[optimal_idx]
default_row = roi_df.iloc[(roi_df['threshold'] - 0.50).abs().argsort()[:1]].iloc[0]

print(f"\nDefault Threshold (0.50) vs Optimal Financial Threshold ({opt_row['threshold']:.2f}):")
print(f"  Default (0.50)  -> Contacted: {default_row['contacted_pct']:.1f}% | Cost: £{default_row['campaign_cost']:,.0f} | Net Profit: £{default_row['net_profit']:,.0f}")
print(f"  OPTIMAL ({opt_row['threshold']:.2f})  -> Contacted: {opt_row['contacted_pct']:.1f}% | Cost: £{opt_row['campaign_cost']:,.0f} | Net Profit: £{opt_row['net_profit']:,.0f}")
print(f"  >> PROFIT UPLIFT: +£{opt_row['net_profit'] - default_row['net_profit']:,.0f} (+{((opt_row['net_profit']/default_row['net_profit'])-1)*100:.1f}%) by switching to value-based thresholding!")

# Assign final operational action flag based on optimal threshold
df['targeted_for_retention'] = (df['churn_probability'] >= opt_row['threshold']).astype(int)

# =====================================================================
# PART D: GENERATE PUBLICATION-QUALITY FIGURES
# =====================================================================
print("\nGenerating model evaluation and ROI optimization charts...")

# Figure 3: ROC Curve Comparison
fpr_lr, tpr_lr, _ = roc_curve(y_test, y_pred_prob_lr)
fpr_rf, tpr_rf, _ = roc_curve(y_test, y_pred_prob_rf)
fpr_gb, tpr_gb, _ = roc_curve(y_test, y_pred_prob_gb)

plt.figure(figsize=(8, 6))
plt.plot(fpr_gb, tpr_gb, color='#2980b9', lw=2.5, label=f'Gradient Boosting (AUC = {auc_gb:.3f})')
plt.plot(fpr_rf, tpr_rf, color='#27ae60', lw=2, linestyle='--', label=f'Random Forest (AUC = {auc_rf:.3f})')
plt.plot(fpr_lr, tpr_lr, color='#e67e22', lw=1.5, linestyle=':', label=f'Logistic Regression (AUC = {auc_lr:.3f})')
plt.plot([0, 1], [0, 1], color='#7f8c8d', linestyle='-', lw=1, label='Random Chance (AUC = 0.500)')
plt.xlabel('False Positive Rate (1 - Specificity)', fontsize=11, fontweight='bold')
plt.ylabel('True Positive Rate (Recall / Sensitivity)', fontsize=11, fontweight='bold')
plt.title('Receiver Operating Characteristic (ROC) Comparison', fontsize=13, fontweight='bold', pad=12)
plt.legend(loc='lower right', frameon=True)
plt.tight_layout()
fig_path_3 = os.path.join(FIG_DIR, '03_roc_curve_comparison.png')
plt.savefig(fig_path_3, dpi=300)
plt.close()

# Figure 4: Cost-Benefit Threshold Curve
fig, ax1 = plt.subplots(figsize=(10, 6))
ax1.plot(roi_df['threshold'], roi_df['net_profit'], color='#2c3e50', lw=2.5, label='Net Retention Profit (£)')
ax1.axvline(opt_row['threshold'], color='#e74c3c', linestyle='--', lw=2, label=f"Optimal Cutoff (T = {opt_row['threshold']:.2f})")
ax1.axvline(0.50, color='#95a5a6', linestyle=':', lw=1.5, label='Default Cutoff (T = 0.50)')
ax1.set_xlabel('Classification Probability Threshold', fontsize=11, fontweight='bold')
ax1.set_ylabel('Net Retention Profit (£)', fontsize=11, fontweight='bold', color='#2c3e50')
ax1.tick_params(axis='y', labelcolor='#2c3e50')

ax2 = ax1.twinx()
ax2.plot(roi_df['threshold'], roi_df['contacted_pct'], color='#3498db', linestyle='-.', lw=1.5, label='% Population Contacted')
ax2.set_ylabel('% Customer Base Contacted', fontsize=11, fontweight='bold', color='#3498db')
ax2.tick_params(axis='y', labelcolor='#3498db')

plt.title('Prescriptive Optimization: Net Retention Profit vs. Churn Threshold', fontsize=13, fontweight='bold', pad=15)
lines1, labels1 = ax1.get_legend_handles_labels()
lines2, labels2 = ax2.get_legend_handles_labels()
ax1.legend(lines1 + lines2, labels1 + labels2, loc='upper right', frameon=True)
plt.tight_layout()
fig_path_4 = os.path.join(FIG_DIR, '04_cost_benefit_threshold_optimization.png')
plt.savefig(fig_path_4, dpi=300)
plt.close()

# Figure 5: Feature Importances
plt.figure(figsize=(10, 6))
sns.barplot(x=importances.values, y=importances.index, palette='viridis')
plt.title('Feature Importances for Customer Churn (Random Forest)', fontsize=13, fontweight='bold', pad=12)
plt.xlabel('Relative Predictive Weight', fontsize=11, fontweight='bold')
plt.ylabel('')
plt.tight_layout()
fig_path_5 = os.path.join(FIG_DIR, '05_feature_importances.png')
plt.savefig(fig_path_5, dpi=300)
plt.close()

# =====================================================================
# PART E: EXPORT SCORED DATASET FOR POWER BI DASHBOARD
# =====================================================================
EXPORT_CSV = "project_1/data/processed/customer_churn_scored.csv"
df.to_csv(EXPORT_CSV, index=False)

# Also write to SQLite
conn = sqlite3.connect("project_1/data/retail.db")
df.to_sql("customer_churn_scored", conn, if_exists="replace", index=False)
conn.close()

print(f"\n[DONE] Scored dataset exported for Power BI at:")
print(f"  -> {EXPORT_CSV}")
print(f"Charts saved in:")
print(f"  -> {FIG_DIR}")
