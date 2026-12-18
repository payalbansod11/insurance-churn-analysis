"""
Generate the synthetic insurance dataset used in this project.

The data is SYNTHETIC: it is created by this script with business rules that
mirror how renewals typically behave in Indian retail insurance (premium hikes,
claim experience, service quality, auto-debit, tenure, sales channel).
No real customer data is used. Running the script again with the same seed
produces exactly the same files.

Output (in this folder):
    customers.csv        one row per customer
    policies.csv         one row per policy, with its renewal outcome
    claims.csv           claims filed in the policy year before renewal
    service_tickets.csv  customer service tickets in the policy year before renewal
"""
from pathlib import Path

import numpy as np
import pandas as pd

SEED = 42
N_CUSTOMERS = 10_000
SNAPSHOT = pd.Timestamp("2026-11-30")          # data "as of" this date
DUE_START = pd.Timestamp("2025-01-01")
DUE_END = pd.Timestamp("2027-02-28")           # renewals after SNAPSHOT are "Upcoming"

rng = np.random.default_rng(SEED)
OUT = Path(__file__).resolve().parent

CITIES = [
    # city, state, tier
    ("Mumbai", "Maharashtra", "Tier 1"), ("Delhi", "Delhi", "Tier 1"),
    ("Bengaluru", "Karnataka", "Tier 1"), ("Chennai", "Tamil Nadu", "Tier 1"),
    ("Hyderabad", "Telangana", "Tier 1"), ("Kolkata", "West Bengal", "Tier 1"),
    ("Pune", "Maharashtra", "Tier 1"), ("Ahmedabad", "Gujarat", "Tier 1"),
    ("Jaipur", "Rajasthan", "Tier 2"), ("Lucknow", "Uttar Pradesh", "Tier 2"),
    ("Indore", "Madhya Pradesh", "Tier 2"), ("Nagpur", "Maharashtra", "Tier 2"),
    ("Bhopal", "Madhya Pradesh", "Tier 2"), ("Gwalior", "Madhya Pradesh", "Tier 2"),
    ("Surat", "Gujarat", "Tier 2"), ("Kochi", "Kerala", "Tier 2"),
    ("Chandigarh", "Chandigarh", "Tier 2"), ("Patna", "Bihar", "Tier 2"),
    ("Rewa", "Madhya Pradesh", "Tier 3"), ("Sagar", "Madhya Pradesh", "Tier 3"),
    ("Satara", "Maharashtra", "Tier 3"), ("Bhilwara", "Rajasthan", "Tier 3"),
    ("Muzaffarpur", "Bihar", "Tier 3"),
]
CITY_W = np.array([9, 9, 8, 6, 6, 5, 6, 5] + [3.5] * 10 + [1.6] * 5, dtype=float)
CITY_W /= CITY_W.sum()


def rand_dates(start, end, n):
    span = (end - start).days
    return start + pd.to_timedelta(rng.integers(0, span + 1, n), unit="D")


# ---------------------------------------------------------------- customers
cid = [f"C{100000 + i}" for i in range(N_CUSTOMERS)]
age = np.clip(rng.normal(39, 11, N_CUSTOMERS).round(), 21, 72).astype(int)
gender = rng.choice(["Male", "Female"], N_CUSTOMERS, p=[0.58, 0.42])
city_idx = rng.choice(len(CITIES), N_CUSTOMERS, p=CITY_W)
customers = pd.DataFrame({
    "customer_id": cid,
    "age": age,
    "gender": gender,
    "city": [CITIES[i][0] for i in city_idx],
    "state": [CITIES[i][1] for i in city_idx],
    "city_tier": [CITIES[i][2] for i in city_idx],
})
n_pol = rng.choice([1, 2, 3], N_CUSTOMERS, p=[0.74, 0.21, 0.05])
customers["num_policies"] = n_pol

# ---------------------------------------------------------------- policies
rows = []
pid = 500000
for c, a, tier, k in zip(customers.customer_id, customers.age, customers.city_tier, n_pol):
    products = rng.choice(["Health", "Motor", "Term Life"], k, replace=False,
                          p=[0.45, 0.40, 0.15])
    for prod in products:
        pid += 1
        rows.append((f"P{pid}", c, a, tier, k, prod))
pol = pd.DataFrame(rows, columns=["policy_id", "customer_id", "age", "city_tier",
                                  "num_policies", "product"])
n = len(pol)

pol["channel"] = rng.choice(["Agent", "Online", "Bancassurance", "Broker"], n,
                            p=[0.40, 0.30, 0.20, 0.10])
pol["plan_type"] = rng.choice(["Basic", "Silver", "Gold"], n, p=[0.40, 0.40, 0.20])
tenure = np.minimum(rng.geometric(0.28, n), 10)          # completed policy years, 1..10
pol["renewal_due_date"] = rand_dates(DUE_START, DUE_END, n)
pol["policy_start_date"] = [d - pd.DateOffset(years=int(t)) for d, t in
                            zip(pol.renewal_due_date, tenure)]
pol["tenure_years"] = tenure

plan_mult = pol.plan_type.map({"Basic": 1.0, "Silver": 1.5, "Gold": 2.2}).to_numpy()
base_si = pol["product"].map({"Health": 500_000, "Motor": 600_000, "Term Life": 10_000_000}).to_numpy()
pol["sum_insured"] = (base_si * plan_mult).round(-4).astype(int)

age_f = 1 + np.clip(pol.age.to_numpy() - 30, 0, None) * 0.035
prem = np.where(pol["product"] == "Health", rng.normal(11_000, 2_000, n) * plan_mult * age_f,
       np.where(pol["product"] == "Motor", rng.normal(9_500, 2_500, n) * plan_mult,
                rng.normal(9_000, 1_500, n) * plan_mult * age_f))
pol["annual_premium"] = np.clip(prem, 2_500, None).round(-1).astype(int)

hike = np.where(pol["product"] == "Health", rng.normal(11, 7, n),
       np.where(pol["product"] == "Motor", rng.normal(3, 8, n), rng.normal(0, 1.5, n)))
hike = np.clip(hike, -15, 40)
pol["renewal_premium"] = (pol.annual_premium * (1 + hike / 100)).round(-1).astype(int)

pol["payment_frequency"] = np.where(
    (pol["product"] != "Motor") & (rng.random(n) < 0.28), "Monthly", "Annual")
p_auto = np.where(pol.channel == "Bancassurance", 0.65, np.where(pol.channel == "Online", 0.45, 0.30))
pol["auto_debit"] = np.where(rng.random(n) < p_auto, "Yes", "No")

# ---------------------------------------------------------------- claims (policy year before renewal)
win_end = pol.renewal_due_date.where(pol.renewal_due_date <= SNAPSHOT, SNAPSHOT)
win_start = pol.renewal_due_date - pd.Timedelta(days=365)
p_claim = pol["product"].map({"Health": 0.20, "Motor": 0.17, "Term Life": 0.0}).to_numpy()
has_claim = rng.random(n) < p_claim
claim_rows = []
cl_id = 900000
claim_info = {}
for i in np.where(has_claim)[0]:
    cl_id += 1
    s, e = win_start.iloc[i], win_end.iloc[i]
    cdate = s + pd.Timedelta(days=int(rng.integers(0, max((e - s).days - 20, 1))))
    status = rng.choice(["Approved", "Partially Approved", "Rejected"], p=[0.68, 0.19, 0.13])
    mean_days = {"Approved": 14, "Partially Approved": 26, "Rejected": 21}[status]
    sdays = int(np.clip(rng.gamma(2.2, mean_days / 2.2), 2, 90))
    amount = int(pol.sum_insured.iloc[i] * rng.uniform(0.02, 0.35) // 100 * 100)
    approved = {"Approved": amount, "Partially Approved": int(amount * rng.uniform(0.4, 0.8) // 100 * 100),
                "Rejected": 0}[status]
    claim_rows.append((f"CL{cl_id}", pol.policy_id.iloc[i], cdate.date(), amount, approved, status,
                       (cdate + pd.Timedelta(days=sdays)).date()))
    claim_info[i] = (status, sdays)
claims = pd.DataFrame(claim_rows, columns=["claim_id", "policy_id", "claim_date", "claim_amount",
                                           "approved_amount", "claim_status", "decision_date"])

# ---------------------------------------------------------------- service tickets
tk_rows = []
tk_id = 700000
n_tk = rng.poisson(0.55, n)
unresolved_cnt = np.zeros(n, dtype=int)
complaint_cnt = np.zeros(n, dtype=int)
for i in np.where(n_tk > 0)[0]:
    s, e = win_start.iloc[i], win_end.iloc[i]
    for _ in range(n_tk[i]):
        tk_id += 1
        ttype = rng.choice(["Complaint", "Query", "Service Request"], p=[0.35, 0.40, 0.25])
        if ttype == "Complaint":
            complaint_cnt[i] += 1
        resolved = rng.random() > (0.28 if ttype == "Complaint" else 0.06)
        if not resolved:
            unresolved_cnt[i] += 1
        tdate = s + pd.Timedelta(days=int(rng.integers(0, max((e - s).days, 1))))
        tk_rows.append((f"T{tk_id}", pol.policy_id.iloc[i], tdate.date(), ttype,
                        "Resolved" if resolved else "Open",
                        int(np.clip(rng.gamma(2, 3), 1, 45)) if resolved else None))
tickets = pd.DataFrame(tk_rows, columns=["ticket_id", "policy_id", "ticket_date", "ticket_type",
                                         "ticket_status", "resolution_days"])

# ---------------------------------------------------------------- renewal outcome (business rules)
claim_status = np.array([claim_info.get(i, ("No Claim", 0))[0] for i in range(n)])
claim_days = np.array([claim_info.get(i, ("No Claim", 0))[1] for i in range(n)])
logit = (
    -1.2
    + 0.065 * np.clip(hike - 8, 0, None)                      # premium hike above ~8%
    - 0.03 * np.clip(-hike, 0, None)                           # price cut helps a little
    + np.select([claim_status == "Rejected", claim_status == "Partially Approved",
                 claim_status == "Approved"], [1.35, 0.6, -0.35], 0.0)
    + 0.45 * (claim_days > 30)
    + 0.55 * np.minimum(unresolved_cnt, 3)
    + 0.15 * complaint_cnt
    - 0.95 * (pol.auto_debit == "Yes").to_numpy()
    - 0.17 * (tenure - 1)
    + pol.channel.map({"Agent": 0.0, "Online": 0.45, "Bancassurance": 0.1, "Broker": 0.3}).to_numpy()
    + pol["product"].map({"Health": 0.0, "Motor": 0.5, "Term Life": -0.45}).to_numpy()
    + 0.3 * (pol.age.to_numpy() < 30) - 0.2 * (pol.age.to_numpy() > 55)
    - 0.55 * (pol.num_policies.to_numpy() > 1)
    + 0.2 * (pol.payment_frequency == "Monthly").to_numpy()
    + pol.city_tier.map({"Tier 1": 0.0, "Tier 2": 0.08, "Tier 3": 0.22}).to_numpy()
    + rng.normal(0, 0.35, n)
)
p_lapse = 1 / (1 + np.exp(-logit))
lapsed = rng.random(n) < p_lapse
pol["renewal_status"] = np.where(pol.renewal_due_date > SNAPSHOT, "Upcoming",
                                 np.where(lapsed, "Lapsed", "Renewed"))

# ---------------------------------------------------------------- a few real-world data issues
# (left in on purpose so the SQL / Python steps show data cleaning)
messy = rng.random(n) < 0.06
pol.loc[messy, "channel"] = pol.loc[messy, "channel"].map(
    lambda s: rng.choice([s.lower(), s.upper(), f" {s} "]))
miss_age = rng.random(N_CUSTOMERS) < 0.015
customers["age"] = customers["age"].astype("Int64")
customers.loc[miss_age, "age"] = pd.NA
tickets["resolution_days"] = tickets["resolution_days"].astype("Int64")
dups = tickets.sample(frac=0.01, random_state=SEED)
tickets = pd.concat([tickets, dups]).sort_values("ticket_id").reset_index(drop=True)

# ---------------------------------------------------------------- write
pol_out = pol[["policy_id", "customer_id", "product", "plan_type", "channel", "policy_start_date",
               "renewal_due_date", "tenure_years", "sum_insured", "annual_premium",
               "renewal_premium", "payment_frequency", "auto_debit", "renewal_status"]].copy()
pol_out["policy_start_date"] = pol_out.policy_start_date.dt.date
pol_out["renewal_due_date"] = pol_out.renewal_due_date.dt.date

customers.to_csv(OUT / "customers.csv", index=False)
pol_out.to_csv(OUT / "policies.csv", index=False)
claims.to_csv(OUT / "claims.csv", index=False)
tickets.to_csv(OUT / "service_tickets.csv", index=False)

obs = pol_out[pol_out.renewal_status != "Upcoming"]
print(f"customers={len(customers):,} policies={len(pol_out):,} claims={len(claims):,} "
      f"tickets={len(tickets):,}")
print(f"observed renewals={len(obs):,}  churn rate={(obs.renewal_status == 'Lapsed').mean():.1%}  "
      f"upcoming={int((pol_out.renewal_status == 'Upcoming').sum()):,}")
