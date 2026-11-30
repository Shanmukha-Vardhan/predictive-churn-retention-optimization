"""
app.py
Minimalist Black & White Executive Churn & Retention Simulator
Framework: Flask + Vanilla JS + Chart.js (Monochrome)
"""

import os
import json
import sqlite3
import numpy as np
import pandas as pd
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

DATA_PATH = "project_1/data/processed/customer_churn_scored.csv"
df = pd.read_csv(DATA_PATH)

@app.route("/")
def index():
    # Pre-calculate baseline metrics
    total_customers = len(df)
    churn_rate = round(df['churn'].mean() * 100, 1)
    total_revenue = round(df['monetary_total'].sum(), 2)
    
    # Revenue at risk: Customers with churn_probability >= 0.50
    rev_at_risk = round(df[df['churn_probability'] >= 0.50]['monetary_total'].sum(), 2)

    # Segment summary
    segments = []
    for seg, grp in df.groupby('segment'):
        segments.append({
            'name': seg,
            'count': int(len(grp)),
            'pct_cust': round(len(grp) * 100 / total_customers, 1),
            'median_spend': round(grp['monetary_total'].median(), 2),
            'total_spend': round(grp['monetary_total'].sum(), 2),
            'churn_rate': round(grp['churn'].mean() * 100, 1)
        })
    segments = sorted(segments, key=lambda x: x['total_spend'], reverse=True)

    # Top 15 high value at-risk customers
    high_value_at_risk = df[df['segment'] == 'At-Risk High-Value'].sort_values(
        by='monetary_total', ascending=False
    ).head(15).to_dict(orient='records')

    return render_template(
        "index.html",
        total_customers=f"{total_customers:,}",
        churn_rate=churn_rate,
        total_revenue=f"£{total_revenue:,.0f}",
        rev_at_risk=f"£{rev_at_risk:,.0f}",
        segments=segments,
        high_value_at_risk=high_value_at_risk
    )

@app.route("/api/simulate", methods=["POST"])
def simulate():
    data = request.json or {}
    cost = float(data.get("cost", 20.0))
    margin = float(data.get("margin", 400.0))
    save_rate = float(data.get("save_rate", 25.0)) / 100.0
    active_threshold = float(data.get("threshold", 0.19))

    y_prob = df['churn_probability'].values
    y_true = df['churn'].values

    # Evaluate across 50 threshold points to build the curve
    thresholds = np.linspace(0.05, 0.95, 46)
    curve_data = []

    for t in thresholds:
        contacted = (y_prob >= t)
        tp = int(np.sum((contacted == 1) & (y_true == 1)))
        fp = int(np.sum((contacted == 1) & (y_true == 0)))
        
        camp_cost = (tp + fp) * cost
        saved = tp * save_rate
        gross_val = saved * margin
        net_profit = gross_val - camp_cost

        curve_data.append({
            'threshold': round(float(t), 2),
            'net_profit': round(float(net_profit), 2),
            'contacted_count': int(tp + fp),
            'contacted_pct': round(float((tp + fp) * 100 / len(df)), 1)
        })

    # Metrics at active threshold
    contacted_active = (y_prob >= active_threshold)
    tp_act = int(np.sum((contacted_active == 1) & (y_true == 1)))
    fp_act = int(np.sum((contacted_active == 1) & (y_true == 0)))
    total_contacted = int(tp_act + fp_act)
    
    act_cost = total_contacted * cost
    act_saved = tp_act * save_rate
    act_gross = act_saved * margin
    act_net = act_gross - act_cost
    roi_pct = round((act_net / act_cost) * 100, 1) if act_cost > 0 else 0.0

    # Baseline at 0.50 cutoff for comparison
    contacted_base = (y_prob >= 0.50)
    tp_b = int(np.sum((contacted_base == 1) & (y_true == 1)))
    fp_b = int(np.sum((contacted_base == 1) & (y_true == 0)))
    base_net = (tp_b * save_rate * margin) - ((tp_b + fp_b) * cost)
    profit_delta = act_net - base_net

    return jsonify({
        'active_metrics': {
            'threshold': round(active_threshold, 2),
            'contacted_count': total_contacted,
            'contacted_pct': round((total_contacted * 100 / len(df)), 1),
            'campaign_cost': round(act_cost, 2),
            'gross_saved': round(act_gross, 2),
            'net_profit': round(act_net, 2),
            'roi_pct': roi_pct,
            'profit_delta': round(profit_delta, 2)
        },
        'curve': curve_data
    })

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5050, debug=False)
