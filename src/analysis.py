"""Matplotlib charts."""
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SQL, OUT = ROOT / "outputs" / "sql_results", ROOT / "outputs" / "charts"
OUT.mkdir(parents=True, exist_ok=True)

def save(name, title):
    plt.title(title); plt.tight_layout(); plt.savefig(OUT / name, dpi=150); plt.close()

d = pd.read_csv(SQL / "department_performance.csv")
plt.figure(figsize=(9, 5)); plt.barh(d.department_name, d.revenue / 1e6); plt.xlabel("Revenue (Rs million)")
save("department_revenue.png", "Revenue by Department")
m = pd.read_csv(SQL / "monthly_trend.csv")
plt.figure(figsize=(11, 5)); plt.plot(m.month, m.visits, marker="o"); plt.xticks(rotation=90)
save("monthly_visits.png", "Monthly Visits")
r = pd.read_csv(SQL / "readmission_rate.csv")
plt.figure(figsize=(9, 5)); plt.bar(r.department_name, r.readmission_pct); plt.xticks(rotation=30); plt.ylabel("%")
save("readmission.png", "30-Day Readmission Rate")
v = pd.read_csv(ROOT / "data" / "clean" / "visits.csv")
plt.figure(figsize=(6, 6)); v.visit_type.value_counts().plot.pie(autopct="%1.1f%%"); plt.ylabel("")
save("visit_type.png", "Visit Type Share")
print("Charts ready")
