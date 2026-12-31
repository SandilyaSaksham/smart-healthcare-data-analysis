# Smart Healthcare Data Analysis System
**Tools:** Python, Pandas, SQL (SQLite), Excel, Power BI

## 1. Problem aur objective
Hospital ka visit aur billing data bikhra aur ganda hota hai. Is project me use clean karke ye sawal jawab kiye gaye hain:
- Kaunsa department kitna revenue laata hai aur uski rating kya hai?
- Mahine ke hisaab se visits aur revenue ka trend kya hai?
- Kis age, gender, city aur diagnosis ke patients zyada aate hain?
- 30 din ke andar readmission kitna hai?

## 2. Data
Data **synthetic** hai (NumPy se random, seed 42), 2025 se 2026 tak: 1,200 patients, 5,000 visits, 24 doctors, 6 departments.

| Table | Columns |
|---|---|
| patients | patient_id, gender, age, city, age_group (cleaning me bana) |
| doctors | doctor_id, doctor_name, department_id |
| departments | department_id, department_name |
| visits | visit_id, patient_id, doctor_id, department_id, visit_type, admit_date, discharge_date, diagnosis, bill_amount, payment_mode, satisfaction (1-5), length_of_stay, readmitted_30d (last do cleaning me bane) |

Raw data me jaan-boojhkar problems daali gayi hain: 40 duplicate visits, 50 missing bills, 30 missing ages aur gender ke alag-alag spelling.

## 3. Flow
    generate_data -> clean_data -> run_sql -> analysis -> excel_report -> dashboard -> build_pbip

| Step | Script (`src/`) | Kya karta hai | Output |
|---|---|---|---|
| 1 | generate_data.py | Raw data banata hai | `data/raw/` |
| 2 | clean_data.py | Duplicates hatata, missing values bharta, naye columns banata | `data/clean/` |
| 3 | run_sql.py | SQLite me load karke `sql/queries.sql` chalata hai | `outputs/healthcare.db`, `outputs/sql_results/` |
| 4 | analysis.py | 4 Matplotlib charts | `outputs/charts/` |
| 5 | excel_report.py | Formula wali Excel report | `outputs/Healthcare_Report.xlsx` |
| 6 | dashboard.py | Offline HTML dashboard | `outputs/dashboard.html` |
| 7 | build_pbip.py | Power BI Project | `powerbi/Healthcare_Dashboard.pbip` |

## 4. Cleaning rules
- Duplicate `visit_id` hata diye.
- Gender ko Male/Female me standardise kiya.
- Missing age: median. Missing bill: usi department aur visit type ka median.
- Readmission: pichhle inpatient discharge ke 1-30 din me dobara inpatient admit.

## 5. SQL queries
kpi_summary, department_performance, monthly_trend, top_doctors (RANK window function), readmission_rate, age_gender, repeat_patients (HAVING).

## 6. Chalane ka tareeka (Python 3.9+)
Zip extract karo, project folder me terminal kholo:

    pip install -r requirements.txt
    python run_all.py

- HTML dashboard: `outputs/dashboard.html` par double-click.
- Excel: `outputs/Healthcare_Report.xlsx` (Summary aur Data sheet).
- Power BI: latest Desktop me `.pbip` kholo, phir Home > Refresh. Na khule to Preview features me Power BI Project on karo.

## 7. Power BI model
Star schema: `visits` fact table; `patients`, `doctors`, `departments`, `Date` dimensions. Pages: Overview, Patients, Performance. Manual tareeka `powerbi/DASHBOARD_GUIDE.md` me hai.

## 8. Results (is synthetic data par)
- Total visits 5,000; unique patients 1,181
- Total revenue lagbhag Rs 10.70 crore; average bill Rs 21,409
- Average rating 3.76 / 5; average inpatient stay 5.0 din
- Sabse zyada revenue: Oncology (lagbhag Rs 3.26 crore)
- 30-day readmission lagbhag 3.9%; sabse zyada General Medicine (4.9%)

## 9. Limitations aur aage ka scope
- Data nakli hai, isliye results asli hospitals par laagu nahi hote.
- Readmission ki definition simplified hai (planned visits alag nahi).
- Aage: real anonymised data, readmission prediction model, auto-refresh.

## 10. Viva
Sawal-jawab `docs/VIVA_QA.md` me hain.
