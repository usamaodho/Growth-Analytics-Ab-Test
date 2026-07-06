"""
generate_data.py
-----------------
Generates a SYNTHETIC dataset simulating new-user acquisition and engagement
for a ride-hailing/delivery style app (inspired by Careem's business model).

This is clearly synthetic data created for portfolio/learning purposes —
it is NOT real company data. Used to practice and demonstrate:
  - A/B test analysis (onboarding flow experiment)
  - Cohort-based retention analysis
  - Churn calculation
  - Growth KPI computation (MAU, NU, retention rate)

Random seed is fixed for reproducibility.
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta

np.random.seed(42)

N_USERS = 8000
START_DATE = datetime(2025, 1, 1)
END_DATE = datetime(2025, 6, 30)

# ---------------------------------------------------------
# 1. Simulate new user signups over 6 months, with growth trend
# ---------------------------------------------------------
days = (END_DATE - START_DATE).days
signup_offsets = np.random.exponential(scale=days / 2, size=N_USERS).astype(int)
signup_offsets = np.clip(signup_offsets, 0, days)
signup_dates = [START_DATE + timedelta(days=int(d)) for d in signup_offsets]

user_ids = [f"U{100000+i}" for i in range(N_USERS)]

# ---------------------------------------------------------
# 2. Assign A/B test group: control (old onboarding) vs variant (new onboarding)
# ---------------------------------------------------------
ab_group = np.random.choice(["control", "variant"], size=N_USERS, p=[0.5, 0.5])

# Variant (new onboarding flow) has a genuinely higher activation rate baked into simulation
# Control: ~28% activate (complete first ride/order within 7 days)
# Variant: ~34% activate
activation_prob = np.where(ab_group == "control", 0.28, 0.34)
activated = np.random.binomial(1, activation_prob)

# ---------------------------------------------------------
# 3. Simulate city, acquisition channel
# ---------------------------------------------------------
cities = np.random.choice(
    ["Karachi", "Dubai", "Cairo", "Amman", "Riyadh"],
    size=N_USERS, p=[0.30, 0.25, 0.20, 0.15, 0.10]
)
channel = np.random.choice(
    ["paid_social", "referral", "organic_search", "influencer", "push_reactivation"],
    size=N_USERS, p=[0.35, 0.20, 0.25, 0.10, 0.10]
)

# ---------------------------------------------------------
# 4. Simulate weekly retention over 12 weeks post-signup (only for activated users)
#    Retention decays week over week, with variant group retaining slightly better
# ---------------------------------------------------------
records = []
for i in range(N_USERS):
    base_retention = 0.55 if ab_group[i] == "variant" else 0.48
    decay = np.random.uniform(0.80, 0.90)
    retained_weeks = []
    p = base_retention if activated[i] else 0.05
    for week in range(1, 13):
        is_retained = np.random.binomial(1, p) if activated[i] else 0
        retained_weeks.append(is_retained)
        p *= decay
    records.append(retained_weeks)

retention_matrix = np.array(records)

df = pd.DataFrame({
    "user_id": user_ids,
    "signup_date": signup_dates,
    "city": cities,
    "acquisition_channel": channel,
    "ab_group": ab_group,
    "activated_7d": activated,
})

for w in range(12):
    df[f"week_{w+1}_active"] = retention_matrix[:, w]

df.to_csv("synthetic_user_data.csv", index=False)
print(f"Generated {len(df)} synthetic user records -> synthetic_user_data.csv")
print(df.head())
