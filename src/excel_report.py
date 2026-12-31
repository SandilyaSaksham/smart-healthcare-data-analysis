"""Formula-based Excel report: Summary sheet Data sheet se calculate hoti hai."""
from pathlib import Path
import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Font, PatternFill

ROOT = Path(__file__).resolve().parents[1]
C = ROOT / "data" / "clean"
df = (pd.read_csv(C / "visits.csv").merge(pd.read_csv(C / "departments.csv"), on="department_id")
      .merge(pd.read_csv(C / "patients.csv"), on="patient_id").sort_values("visit_id"))
df = df[["visit_id", "patient_id", "department_name", "visit_type", "admit_date", "diagnosis", "gender",
         "age", "bill_amount", "payment_mode", "satisfaction", "length_of_stay", "readmitted_30d"]]

wb = Workbook(); s = wb.active; s.title = "Summary"; data = wb.create_sheet("Data")
data.append(list(df.columns))
for row in df.itertuples(index=False):
    data.append(list(row))
last = len(df) + 1
rng = lambda col: f"Data!${col}$2:${col}${last}"

s.append(["Smart Healthcare - Summary (synthetic data)"]); s.append([])
s.append(["KPI", "Value"])
for label, f, fmt in [("Total Visits", f"=COUNT({rng('A')})", "#,##0"),
        ("Total Revenue (Rs)", f"=SUM({rng('I')})", "#,##0"),
        ("Average Bill (Rs)", f"=AVERAGE({rng('I')})", "#,##0"),
        ("Average Rating (1-5)", f"=AVERAGE({rng('K')})", "0.00"),
        ("Avg Inpatient Stay (days)", f'=AVERAGEIF({rng("D")},"Inpatient",{rng("L")})', "0.0")]:
    s.append([label, f]); s.cell(s.max_row, 2).number_format = fmt
s.append([])
s.append(["Department", "Visits", "Revenue (Rs)", "Avg Rating", "Readmission %"]); head = s.max_row
for name in sorted(df.department_name.unique()):
    r = s.max_row + 1
    s.append([name, f"=COUNTIF({rng('C')},A{r})", f"=SUMIF({rng('C')},A{r},{rng('I')})",
              f"=AVERAGEIF({rng('C')},A{r},{rng('K')})",
              f'=IFERROR(SUMIFS({rng("M")},{rng("C")},A{r})/COUNTIFS({rng("C")},A{r},{rng("D")},"Inpatient"),0)'])
    for col, fmt in zip(range(2, 6), ["#,##0", "#,##0", "0.00", "0.0%"]):
        s.cell(r, col).number_format = fmt

chart = BarChart(); chart.title = "Revenue by Department"
chart.add_data(Reference(s, min_col=3, min_row=head, max_row=s.max_row), titles_from_data=True)
chart.set_categories(Reference(s, min_col=1, min_row=head + 1, max_row=s.max_row))
chart.legend = None; chart.roundedCorners = False; chart.title.overlay = False
chart.x_axis.delete = False; chart.y_axis.delete = False; chart.width = 20
s.add_chart(chart, "G3")

for ws in wb:
    for row in ws.iter_rows():
        for cell in row:
            cell.font = Font(name="Arial")
for cell in [*s[3][:2], *s[head], *data[1]]:
    cell.font = Font(name="Arial", bold=True, color="FFFFFF"); cell.fill = PatternFill("solid", fgColor="1F4E78")
s["A1"].font = Font(name="Arial", bold=True, size=14)
for col, w in zip("ABCDE", [28, 16, 18, 13, 16]):
    s.column_dimensions[col].width = w
for i in range(13):
    data.column_dimensions[chr(65 + i)].width = 17
data.freeze_panes = "A2"; data.auto_filter.ref = data.dimensions
wb.save(ROOT / "outputs" / "Healthcare_Report.xlsx")
print("Excel report ready")
