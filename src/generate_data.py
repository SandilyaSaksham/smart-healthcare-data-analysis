"""Synthetic (nakli) hospital data banata hai, jisme jaan-boojhkar kuch gandagi hai."""
from pathlib import Path
import numpy as np, pandas as pd

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(42)

depts = ["Cardiology", "Orthopedics", "Neurology", "Pediatrics", "General Medicine", "Oncology"]
base_cost = [45000, 38000, 42000, 12000, 8000, 75000]
diag = [["Hypertension", "Heart Disease"], ["Fracture", "Arthritis"], ["Migraine", "Stroke"],
        ["Asthma", "Viral Fever"], ["Diabetes", "Viral Fever"], ["Breast Cancer", "Lung Cancer"]]

pd.DataFrame({"department_id": range(1, 7), "department_name": depts}).to_csv(RAW / "departments.csv", index=False)
pd.DataFrame({"doctor_id": range(1, 25), "doctor_name": [f"Dr. {i:02d}" for i in range(1, 25)],
              "department_id": [(i % 6) + 1 for i in range(24)]}).to_csv(RAW / "doctors.csv", index=False)

n = 1200
pat = pd.DataFrame({"patient_id": range(1, n + 1),
    "gender": rng.choice(["Male", "Female", "male", "F", "M"], n, p=[.4, .4, .08, .06, .06]),
    "age": rng.integers(1, 90, n).astype(float),
    "city": rng.choice(["Lucknow", "Kanpur", "Varanasi", "Agra", "Prayagraj"], n, p=[.4, .2, .15, .15, .1])})
pat.loc[rng.choice(n, 30, replace=False), "age"] = np.nan
pat.to_csv(RAW / "patients.csv", index=False)

rows = []
for v in range(1, 5001):
    d = int(rng.integers(0, 6))
    vtype = rng.choice(["OPD", "Inpatient", "Emergency"], p=[.55, .3, .15])
    admit = pd.Timestamp("2025-01-01") + pd.Timedelta(days=int(rng.integers(0, 730)))
    stay = 0 if vtype == "OPD" else int(rng.integers(1, 10))
    factor = {"OPD": .15, "Inpatient": 1.0, "Emergency": .6}[vtype]
    bill = round(base_cost[d] * factor * rng.uniform(.6, 1.5) + stay * 1500, 2)
    rows.append([v, int(rng.integers(1, n + 1)), d + 1 + 6 * int(rng.integers(0, 4)), d + 1, vtype,
                 admit.date(), (admit + pd.Timedelta(days=stay)).date(), str(rng.choice(diag[d])), bill,
                 str(rng.choice(["Insurance", "Cash", "UPI", "Card"], p=[.4, .2, .3, .1])),
                 int(rng.choice([1, 2, 3, 4, 5], p=[.05, .08, .2, .4, .27]))])
cols = ["visit_id", "patient_id", "doctor_id", "department_id", "visit_type", "admit_date",
        "discharge_date", "diagnosis", "bill_amount", "payment_mode", "satisfaction"]
vis = pd.DataFrame(rows, columns=cols)
vis.loc[rng.choice(5000, 50, replace=False), "bill_amount"] = np.nan
pd.concat([vis, vis.sample(40, random_state=1)]).to_csv(RAW / "visits.csv", index=False)
print("Raw data ready")
