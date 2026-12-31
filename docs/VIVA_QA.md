# Viva / Interview sawal

**Project kya karta hai?** Hospital ke visit data ko clean, analyse aur visualise karta hai taaki department performance, patient trends aur readmission dikh sake.

**Data kahan se aaya?** Synthetic hai, Python (NumPy) se banaya, kyunki asli patient data private hota hai.

**Cleaning me kya kiya?** Duplicate visits hataye, gender values standardise ki, missing age me median bhara, missing bill me department + visit type ka median bhara.

**Median kyun, mean kyun nahi?** Median par outliers ka asar kam hota hai.

**Readmission kaise nikala?** Inpatient discharge ke 1 se 30 din ke andar usi patient ka dobara inpatient admit. Ye simplified definition hai (planned visits alag nahi ki).

**WHERE vs HAVING?** WHERE grouping se pehle rows filter karta hai, HAVING grouping ke baad groups.

**Window function kahan use kiya?** top_doctors me RANK() se har department ke top 2 doctors.

**Star schema kya hai?** Beech me fact table (visits), aas-paas dimension tables (patients, doctors, departments, date).

**DAX measure vs calculated column?** Measure filter ke hisaab se query time par calculate hota hai, column har row ke liye model me store hota hai.

**Limitations / aage kya?** Data synthetic hai; aage real anonymised data, readmission prediction model aur auto-refresh jod sakte hain.
