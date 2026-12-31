# Smart Healthcare Data Analysis System
**Tools:** Python, Pandas, SQL (SQLite), Excel, Power BI

## Dashboard Screenshots
![Overview](screenshots/overview.png)
![Patients](screenshots/patients.png)
![Performance](screenshots/performance.png)

## 1. Objective
Hospital visit and billing data is often scattered and messy. This project cleans it and answers:
- Which departments generate the most revenue, and how are they rated?
- How do visits and revenue change month by month?
- Which age groups, genders, cities and diagnoses account for the most visits?
- What is the 30-day readmission rate?

## 2. Data
The data is **synthetic** (generated with NumPy, seed 42) for 2025 and 2026: 1,200 patients, 5,000 visits, 24 doctors and 6 departments.

| Table | Columns |
|---|---|
| patients | patient_id, gender, age, city, age_group (derived) |
| doctors | doctor_id, doctor_name, department_id |
| departments | department_id, department_name |
| visits | visit_id, patient_id, doctor_id, department_id, visit_type, admit_date, discharge_date, diagnosis, bill_amount, payment_mode, satisfaction (1-5), length_of_stay (derived), readmitted_30d (derived) |

The raw data deliberately contains 40 duplicate visits, 50 missing bills, 30 missing ages and inconsistent gender labels.

## 3. Pipeline
| Step | Script in `src/` | Purpose | Output |
|---|---|---|---|
| 1 | generate_data.py | Creates raw data | `data/raw/` |
| 2 | clean_data.py | Removes duplicates, fills missing values, adds columns | `data/clean/` |
| 3 | run_sql.py | Loads SQLite and runs `sql/queries.sql` | `outputs/sql_results/` |
| 4 | analysis.py | Draws Matplotlib charts | `outputs/charts/` |
| 5 | excel_report.py | Builds a formula-based Excel report | `outputs/Healthcare_Report.xlsx` |
| 6 | dashboard.py | Builds an offline HTML dashboard | `outputs/dashboard.html` |
| 7 | build_pbip.py | Builds the Power BI project | `powerbi/Healthcare_Dashboard.pbip` |

## 4. Cleaning Rules
- Duplicate `visit_id` rows are removed.
- Gender is standardised to Male or Female.
- Missing age is filled with the median age.
- Missing bill is filled with the median for the same department and visit type.
- Readmission means a new inpatient admission 1 to 30 days after the previous inpatient discharge.

## 5. SQL Queries
KPI summary, department performance, monthly trend, top doctors (`RANK` window function), readmission rate, age and gender analysis, and repeat patients (`HAVING`).

## 6. How to Run
Requires Python 3.9 or later.

    pip install -r requirements.txt
    python run_all.py

- Open `outputs/dashboard.html` in a browser.
- Open `powerbi/Healthcare_Dashboard.pbip` in Power BI Desktop and click **Home > Refresh**.

## 7. Power BI Model
A star schema with `visits` as the fact table and `patients`, `doctors`, `departments` and `Date` as dimensions. Report pages: Overview, Patients and Performance.

## 8. Results (on synthetic data)
- 5,000 visits by 1,181 unique patients
- Total revenue of about Rs 10.70 crore, with an average bill of Rs 21,409
- Average rating of 3.76 out of 5 and average inpatient stay of 5.0 days
- Oncology earns the most revenue (about Rs 3.26 crore)
- 30-day readmission is about 3.9%, highest in General Medicine (4.9%)

## 9. Limitations and Future Scope
- The data is synthetic, so the results do not describe real hospitals.
- The readmission definition is simplified and does not separate planned visits.
- Possible next steps: real anonymised data, a readmission prediction model and automatic refresh.
