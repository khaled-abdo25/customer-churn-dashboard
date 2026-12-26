"""Generate a synthetic customer table for the churn dashboard.

Invented people, plans and amounts. Run:  python generate_data.py
"""
import csv
import random
from datetime import date, timedelta

random.seed(770315)

PLANS = [("Basic", 199), ("Standard", 349), ("Premium", 599)]
PLAN_WEIGHT = [0.46, 0.36, 0.18]
CONTRACTS = [("Monthly", 0.62), ("Annual", 0.38)]
REASONS = [
    "Too expensive",
    "Switched to a competitor",
    "Missing features I need",
    "Too hard to use",
    "No longer needed",
    "Poor support experience",
]

rows = []
start = date(2024, 1, 1)

for i in range(1, 2401):
    plan, fee = random.choices(PLANS, PLAN_WEIGHT)[0]
    contract = random.choices([c[0] for c in CONTRACTS], [c[1] for c in CONTRACTS])[0]
    signup = start + timedelta(days=random.randint(0, 640))

    # churn risk falls as tenure grows; annual contracts churn less; cheaper plans churn more
    base = 0.62 if plan == "Basic" else 0.44 if plan == "Standard" else 0.30
    if contract == "Annual":
        base *= 0.62
    tenure = min(36, max(1, int(random.expovariate(1 / 10)) + 1))
    tenure_factor = max(0.18, 1.0 - tenure * 0.035)
    churned = random.random() < base * tenure_factor
    reason = random.choices(REASONS, [0.26, 0.22, 0.18, 0.13, 0.13, 0.08])[0] if churned else ""

    rows.append({
        "customer_id": f"CUST-{i:05d}",
        "signup_date": signup.isoformat(),
        "plan": plan,
        "contract": contract,
        "monthly_fee": fee,
        "tenure_months": tenure,
        "support_tickets": random.choices([0, 1, 2, 3, 5, 8], [0.38, 0.27, 0.16, 0.10, 0.06, 0.03])[0],
        "last_active_days": random.randint(1, 90) if not churned else random.randint(30, 210),
        "churned": int(churned),
        "churn_reason": reason,
    })

with open("customers.csv", "w", newline="", encoding="utf-8") as fh:
    writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
    writer.writeheader()
    writer.writerows(rows)

churned = sum(r["churned"] for r in rows)
print(f"wrote {len(rows)} customers, churned {churned} ({churned/len(rows)*100:.1f}%)")
