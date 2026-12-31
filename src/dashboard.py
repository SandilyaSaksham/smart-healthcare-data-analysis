"""Offline interactive dashboard: outputs/dashboard.html (internet ki zarurat nahi)."""
from pathlib import Path
import json, pandas as pd

ROOT = Path(__file__).resolve().parents[1]
C = ROOT / "data" / "clean"
df = (pd.read_csv(C / "visits.csv").merge(pd.read_csv(C / "departments.csv"), on="department_id")
      .merge(pd.read_csv(C / "patients.csv"), on="patient_id"))
df["year"] = df.admit_date.str[:4]
df["month"] = df.admit_date.str[:7]
cols = ["year", "month", "department_name", "city", "visit_type", "diagnosis", "age_group",
        "payment_mode", "patient_id", "bill_amount", "satisfaction", "length_of_stay", "readmitted_30d"]

PAGE = """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Smart Healthcare Dashboard</title>
<style>
:root{--bg:#eef4f4;--card:#fff;--ink:#12343b;--line:#c9dcdc;--bar:#0f7c80;color-scheme:light}
@media(prefers-color-scheme:dark){:root{--bg:#0e2227;--card:#153038;--ink:#e3f1f1;--line:#2b4b53;--bar:#4cc3bd;color-scheme:dark}}
body{margin:0;padding:20px;background:var(--bg);color:var(--ink);font:14px "Segoe UI",Arial,sans-serif}
h1{margin:0 0 4px}h2{font-size:15px;margin:0 0 10px}
select{margin:10px 8px 14px 4px;padding:6px;background:var(--card);color:var(--ink);border:1px solid var(--line)}
#kpis,#grid{display:grid;gap:12px;grid-template-columns:repeat(auto-fit,minmax(150px,1fr))}
#grid{grid-template-columns:repeat(auto-fit,minmax(min(360px,100%),1fr));margin-top:12px}
.box{background:var(--card);border:1px solid var(--line);padding:14px}
.box b{display:block;font-size:24px}
.row{display:grid;grid-template-columns:120px 1fr 80px;gap:8px;align-items:center;margin:4px 0}
.row i{height:12px;background:var(--bar);display:block}.row span:last-child{text-align:right}
</style>
<h1>Smart Healthcare Dashboard</h1><div>Synthetic (nakli) data, 2025 se 2026</div>
<div id="filters"></div><div id="kpis"></div><div id="grid"></div>
<script>
const D=__DATA__, I={};D.columns.forEach((c,i)=>I[c]=i);
const F=[["year","Year"],["department_name","Department"],["city","City"],["visit_type","Visit type"]];
const fmt=n=>Math.round(n).toLocaleString("en-IN");
F.forEach(([k,label])=>{const l=document.createElement("label");l.textContent=label+" ";
const s=document.createElement("select");s.id=k;s.add(new Option("All",""));
[...new Set(D.data.map(r=>r[I[k]]))].sort().forEach(v=>s.add(new Option(v,v)));s.onchange=draw;l.append(s);filters.append(l)});
function group(rows,key,fn){const g={};rows.forEach(r=>(g[r[I[key]]]??=[]).push(r));
return Object.keys(g).sort().map(k=>[k,fn(g[k])])}
const sum=(a,k)=>a.reduce((t,r)=>t+r[I[k]],0);
const readm=a=>{const n=a.filter(r=>r[I.visit_type]=="Inpatient").length;return n?100*sum(a,"readmitted_30d")/n:0};
function panel(title,items,show=fmt){const m=Math.max(...items.map(x=>x[1]),1e-9);
return `<div class="box"><h2>${title}</h2>`+items.map(([k,v])=>
`<div class="row"><span>${k}</span><span><i style="width:${100*v/m}%"></i></span><span>${show(v)}</span></div>`).join("")+"</div>"}
function draw(){const rows=D.data.filter(r=>F.every(([k])=>{const v=document.getElementById(k).value;return !v||String(r[I[k]])==v}));
if(!rows.length){kpis.innerHTML="";grid.innerHTML="<div class='box'>Is filter me koi visit nahi. Filter badlo.</div>";return}
const ip=rows.filter(r=>r[I.visit_type]=="Inpatient");
kpis.innerHTML=[["Visits",fmt(rows.length)],["Patients",fmt(new Set(rows.map(r=>r[I.patient_id])).size)],
["Revenue (Rs)",fmt(sum(rows,"bill_amount"))],["Average bill (Rs)",fmt(sum(rows,"bill_amount")/rows.length)],
["Rating out of 5",(sum(rows,"satisfaction")/rows.length).toFixed(2)],
["Inpatient stay (days)",ip.length?(sum(ip,"length_of_stay")/ip.length).toFixed(1):"-"],
["30-day readmission",ip.length?readm(rows).toFixed(1)+"%":"-"]].map(([l,v])=>`<div class="box">${l}<b>${v}</b></div>`).join("");
const rev=a=>sum(a,"bill_amount"),n=a=>a.length;
grid.innerHTML=panel("Monthly revenue (Rs)",group(rows,"month",rev))+panel("Revenue by department (Rs)",group(rows,"department_name",rev))+
panel("Readmission % by department",group(rows,"department_name",readm),v=>v.toFixed(1)+"%")+panel("Visits by diagnosis",group(rows,"diagnosis",n))+
panel("Visits by age group",group(rows,"age_group",n))+panel("Visits by city",group(rows,"city",n))+
panel("Visits by type",group(rows,"visit_type",n))+panel("Revenue by payment mode (Rs)",group(rows,"payment_mode",rev))}
draw();
</script></html>"""

data = df[cols].to_json(orient="split", index=False)
(ROOT / "outputs" / "dashboard.html").write_text(PAGE.replace("__DATA__", data), encoding="utf-8")
print("Dashboard ready: outputs/dashboard.html")
