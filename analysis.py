"""
analysis.py
-----------
Core growth analytics on the synthetic dataset:
  1. A/B Test: statistical significance of onboarding flow on activation rate
  2. Cohort retention analysis (weekly, by signup month)
  3. Churn rate calculation
  4. Growth KPIs: NU (new users), MAU proxy, activation rate, retention rate
  5. Segmentation by acquisition channel & city
Outputs: printed stats + PNG charts + CSVs ready for Power BI import
"""

import pandas as pd
import numpy as np
from scipy import stats
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_style("whitegrid")
df = pd.read_csv("synthetic_user_data.csv", parse_dates=["signup_date"])

week_cols = [f"week_{i}_active" for i in range(1, 13)]

# ===========================================================
# 1. A/B TEST — Activation Rate (Control vs Variant onboarding)
# ===========================================================
control = df[df.ab_group == "control"]
variant = df[df.ab_group == "variant"]

c_conv = control.activated_7d.sum()
c_n = len(control)
v_conv = variant.activated_7d.sum()
v_n = len(variant)

c_rate = c_conv / c_n
v_rate = v_conv / v_n

# Two-proportion z-test
count = np.array([v_conv, c_conv])
nobs = np.array([v_n, c_n])
p_pool = count.sum() / nobs.sum()
se = np.sqrt(p_pool * (1 - p_pool) * (1/nobs[0] + 1/nobs[1]))
z = (v_rate - c_rate) / se
p_value = 2 * (1 - stats.norm.cdf(abs(z)))

lift = (v_rate - c_rate) / c_rate * 100

print("=" * 60)
print("A/B TEST RESULTS: Onboarding Flow -> 7-Day Activation Rate")
print("=" * 60)
print(f"Control group:  n={c_n:,}  activation rate={c_rate:.2%}")
print(f"Variant group:  n={v_n:,}  activation rate={v_rate:.2%}")
print(f"Relative lift:  {lift:+.1f}%")
print(f"Z-statistic:    {z:.3f}")
print(f"P-value:        {p_value:.5f}")
print(f"Statistically significant at 95% CI: {'YES' if p_value < 0.05 else 'NO'}")
print()

# ===========================================================
# 2. RETENTION CURVES (weekly, by AB group)
# ===========================================================
retention_by_group = df.groupby("ab_group")[week_cols].mean()
retention_by_group.columns = [f"Week {i}" for i in range(1, 13)]
print("WEEKLY RETENTION RATE BY GROUP:")
print(retention_by_group.round(3))
print()

plt.figure(figsize=(9, 5))
for grp in ["control", "variant"]:
    plt.plot(range(1, 13), retention_by_group.loc[grp], marker="o", label=grp.capitalize())
plt.title("Weekly User Retention: Control vs Variant Onboarding")
plt.xlabel("Weeks Since Signup")
plt.ylabel("Retention Rate")
plt.legend()
plt.tight_layout()
plt.savefig("retention_curve.png", dpi=150)
plt.close()
print("Saved chart -> retention_curve.png")

# ===========================================================
# 3. CHURN RATE (users active week 1 but inactive by week 4)
# ===========================================================
week1_active = df[df.week_1_active == 1]
churned_by_week4 = week1_active[week1_active.week_4_active == 0]
churn_rate = len(churned_by_week4) / len(week1_active)
print(f"\n30-DAY CHURN RATE (active wk1, inactive wk4): {churn_rate:.2%}")

# ===========================================================
# 4. MONTHLY COHORT RETENTION (signup month x week-4 retention)
# ===========================================================
df["signup_month"] = df.signup_date.dt.to_period("M")
cohort_retention = df.groupby("signup_month")[["week_1_active", "week_4_active", "week_12_active"]].mean()
cohort_retention.columns = ["W1 Retention", "W4 Retention", "W12 Retention"]
print("\nCOHORT RETENTION BY SIGNUP MONTH:")
print(cohort_retention.round(3))

# ===========================================================
# 5. GROWTH KPIs: NU by month, channel performance
# ===========================================================
nu_by_month = df.groupby("signup_month").size()
print("\nNEW USERS (NU) BY MONTH:")
print(nu_by_month)

channel_perf = df.groupby("acquisition_channel").agg(
    new_users=("user_id", "count"),
    activation_rate=("activated_7d", "mean"),
    w4_retention=("week_4_active", "mean")
).sort_values("new_users", ascending=False)
print("\nCHANNEL PERFORMANCE:")
print(channel_perf.round(3))

plt.figure(figsize=(9, 5))
channel_perf["activation_rate"].sort_values().plot(kind="barh", color="#1f4e79")
plt.title("7-Day Activation Rate by Acquisition Channel")
plt.xlabel("Activation Rate")
plt.tight_layout()
plt.savefig("channel_activation.png", dpi=150)
plt.close()
print("\nSaved chart -> channel_activation.png")

# ===========================================================
# 6. EXPORT CLEAN TABLES FOR POWER BI
# ===========================================================
retention_by_group.reset_index().to_csv("powerbi_retention_by_group.csv", index=False)
cohort_retention.reset_index().to_csv("powerbi_cohort_retention.csv", index=False)
channel_perf.reset_index().to_csv("powerbi_channel_performance.csv", index=False)
nu_by_month.reset_index(name="new_users").to_csv("powerbi_nu_by_month.csv", index=False)

summary = {
    "control_activation_rate": round(c_rate, 4),
    "variant_activation_rate": round(v_rate, 4),
    "relative_lift_pct": round(lift, 2),
    "p_value": round(p_value, 5),
    "significant": bool(p_value < 0.05),
    "churn_rate_30d": round(churn_rate, 4),
}
pd.DataFrame([summary]).to_csv("ab_test_summary.csv", index=False)
print("\nExported 5 CSVs ready for Power BI import.")
