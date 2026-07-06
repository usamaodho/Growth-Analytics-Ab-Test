# Growth Analytics: Onboarding A/B Test & Retention Cohort Analysis

A self-directed portfolio project simulating growth analytics for a ride-hailing/delivery
style app — inspired by real-world consumer app growth workflows (acquisition, activation,
retention, churn).

> **Note on data:** This project uses a synthetically generated dataset (`generate_data.py`)
> built with NumPy/Pandas to model realistic user behavior patterns. It is not real company
> data — it was built to practice and demonstrate the analytical methods used in growth
> analytics roles (A/B testing, cohort retention, churn analysis, KPI reporting).

## What this project does

1. **A/B Test Analysis** — Tests whether a new onboarding flow ("variant") improves
   7-day user activation rate vs the existing flow ("control"), using a two-proportion
   z-test for statistical significance.
2. **Cohort Retention Analysis** — Tracks weekly retention for 12 weeks post-signup,
   broken out by signup month and by test group.
3. **Churn Rate Calculation** — Computes 30-day churn among activated users.
4. **Growth KPI Reporting** — New user (NU) counts by month, activation rate and
   week-4 retention by acquisition channel.
5. **Power BI-Ready Exports** — Clean, aggregated CSVs designed to be dropped straight
   into a Power BI dashboard for stakeholder-facing visualization.

## Key Findings (from this run)

- New onboarding flow drove a **statistically significant +20% relative lift** in
  7-day activation (29.5% → 35.5%, p < 0.001)
- Retention advantage persisted through week 12 (variant retained ~33% better than control)
- 30-day churn rate among activated users: ~69%, highlighting a major retention opportunity
- Paid social and referral were the highest-volume acquisition channels; push
  reactivation had the highest activation rate per user acquired

## Tech Stack

- Python: Pandas, NumPy, SciPy (statistical testing), Matplotlib, Seaborn
- Power BI (for the dashboard layer — import the `powerbi_*.csv` files)

## Files

| File | Purpose |
|---|---|
| `generate_data.py` | Generates the synthetic dataset |
| `analysis.py` | Runs A/B test, retention, churn, KPI analysis |
| `synthetic_user_data.csv` | Raw generated dataset |
| `powerbi_retention_by_group.csv` | Weekly retention by A/B group |
| `powerbi_cohort_retention.csv` | Retention by signup-month cohort |
| `powerbi_channel_performance.csv` | Acquisition channel performance |
| `powerbi_nu_by_month.csv` | New user counts by month |
| `ab_test_summary.csv` | A/B test statistical summary |
| `retention_curve.png`, `channel_activation.png` | Output charts |

## How to run

```bash
pip install pandas numpy scipy matplotlib seaborn
python generate_data.py
python analysis.py
```

## Next steps

- Build the Power BI dashboard on top of the exported CSVs (retention curves,
  channel performance, cohort heatmap)
- Extend with a cost-per-activation metric by blending in simulated channel spend
