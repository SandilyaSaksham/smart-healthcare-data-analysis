-- name: kpi_summary
SELECT COUNT(*) AS total_visits, COUNT(DISTINCT patient_id) AS unique_patients,
       ROUND(SUM(bill_amount),0) AS total_revenue, ROUND(AVG(bill_amount),0) AS avg_bill,
       ROUND(AVG(satisfaction),2) AS avg_rating FROM visits;

-- name: department_performance
SELECT d.department_name, COUNT(*) AS visits, ROUND(SUM(v.bill_amount),0) AS revenue,
       ROUND(AVG(v.satisfaction),2) AS rating
FROM visits v JOIN departments d USING (department_id)
GROUP BY d.department_name ORDER BY revenue DESC;

-- name: monthly_trend
SELECT strftime('%Y-%m', admit_date) AS month, COUNT(*) AS visits, ROUND(SUM(bill_amount),0) AS revenue
FROM visits GROUP BY month ORDER BY month;

-- name: top_doctors
SELECT doctor_name, department_name, revenue, rnk FROM (
  SELECT dr.doctor_name, d.department_name, ROUND(SUM(v.bill_amount),0) AS revenue,
         RANK() OVER (PARTITION BY d.department_name ORDER BY SUM(v.bill_amount) DESC) AS rnk
  FROM visits v JOIN doctors dr USING (doctor_id)
  JOIN departments d ON d.department_id = dr.department_id
  GROUP BY dr.doctor_id) WHERE rnk <= 2;

-- name: readmission_rate
SELECT d.department_name, COUNT(*) AS inpatient_visits,
       ROUND(100.0*SUM(readmitted_30d)/COUNT(*),2) AS readmission_pct
FROM visits v JOIN departments d USING (department_id)
WHERE visit_type='Inpatient' GROUP BY d.department_name ORDER BY readmission_pct DESC;

-- name: age_gender
SELECT p.age_group, p.gender, COUNT(*) AS visits, ROUND(AVG(v.bill_amount),0) AS avg_bill
FROM visits v JOIN patients p USING (patient_id) GROUP BY p.age_group, p.gender;

-- name: repeat_patients
SELECT patient_id, COUNT(*) AS visits, ROUND(SUM(bill_amount),0) AS total_spent
FROM visits GROUP BY patient_id HAVING COUNT(*) >= 8 ORDER BY total_spent DESC LIMIT 20;
