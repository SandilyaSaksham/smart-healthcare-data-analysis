"""Pandas cleaning: duplicates, missing values, text standardise, naye columns."""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW, CLEAN = ROOT / "data" / "raw", ROOT / "data" / "clean"
CLEAN.mkdir(parents=True, exist_ok=True)

pat = pd.read_csv(RAW / "patients.csv").drop_duplicates("patient_id")
pat["gender"] = pat["gender"].str.strip().str.upper().str[0].map({"M": "Male", "F": "Female"})
pat["age"] = pat["age"].fillna(pat["age"].median()).astype(int)
pat["age_group"] = pd.cut(pat["age"], [0, 17, 35, 55, 200], labels=["0-17", "18-35", "36-55", "56+"])

vis = pd.read_csv(RAW / "visits.csv", parse_dates=["admit_date", "discharge_date"])
vis = vis.drop_duplicates("visit_id")
# missing bill: same department + visit type ka median
vis["bill_amount"] = vis["bill_amount"].fillna(
    vis.groupby(["department_id", "visit_type"])["bill_amount"].transform("median"))
vis["length_of_stay"] = (vis["discharge_date"] - vis["admit_date"]).dt.days

# 30-day readmission: pichhle inpatient discharge ke 1-30 din me dobara inpatient admit
ip = vis[vis["visit_type"] == "Inpatient"].sort_values(["patient_id", "admit_date"])
gap = (ip["admit_date"] - ip.groupby("patient_id")["discharge_date"].shift()).dt.days
vis["readmitted_30d"] = 0
vis.loc[ip.index[gap.between(1, 30)], "readmitted_30d"] = 1

pat.to_csv(CLEAN / "patients.csv", index=False)
vis.to_csv(CLEAN / "visits.csv", index=False)
for name in ["departments", "doctors"]:
    pd.read_csv(RAW / f"{name}.csv").to_csv(CLEAN / f"{name}.csv", index=False)
print(f"Clean data ready: {len(vis)} visits, {len(pat)} patients")
