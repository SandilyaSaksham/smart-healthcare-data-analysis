"""Power BI Project (.pbip) banata hai. Data M query ke andar hi embed hai, path badalne ki zarurat nahi."""
from pathlib import Path
import base64, json, zlib, pandas as pd

ROOT = Path(__file__).resolve().parents[1]
NAME = "Healthcare_Dashboard"
P = ROOT / "powerbi"
SM, RP = P / f"{NAME}.SemanticModel", P / f"{NAME}.Report"
SM.mkdir(parents=True, exist_ok=True); RP.mkdir(parents=True, exist_ok=True)
def dump(path, obj): path.write_text(json.dumps(obj, indent=2), encoding="utf-8")

def table(name):
    df = pd.read_csv(ROOT / "data" / "clean" / f"{name}.csv")
    cols, types = [], []
    for c in df.columns:
        if c.endswith("_date"): dt, mt = "dateTime", "type date"
        elif df[c].dtype.kind == "i": dt, mt = "int64", "Int64.Type"
        elif df[c].dtype.kind == "f": dt, mt = "double", "type number"
        else: dt, mt = "string", "type text"
        cols.append({"name": c, "dataType": dt, "sourceColumn": c,
                     "summarizeBy": "none"})
        types.append(f'{{"{c}", {mt}}}')
    z = zlib.compressobj(9, zlib.DEFLATED, -15)
    b64 = base64.b64encode(z.compress(df.to_csv(index=False).encode()) + z.flush()).decode()
    m = ["let",
         f'    Bin = Binary.Decompress(Binary.FromText("{b64}", BinaryEncoding.Base64), Compression.Deflate),',
         '    Csv = Csv.Document(Bin, [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),',
         "    Head = Table.PromoteHeaders(Csv),",
         f'    Typed = Table.TransformColumnTypes(Head, {{{", ".join(types)}}}, "en-US")',
         "in", "    Typed"]
    return {"name": name, "columns": cols,
            "partitions": [{"name": name, "mode": "import", "source": {"type": "m", "expression": m}}]}

tables = [table(t) for t in ["visits", "patients", "doctors", "departments"]]
IP = 'visits[visit_type] = "Inpatient"'
measures = [
    ("Total Visits", "COUNTROWS(visits)", "#,0"),
    ("Total Revenue", "SUM(visits[bill_amount])", "#,0"),
    ("Avg Bill", "AVERAGE(visits[bill_amount])", "#,0"),
    ("Unique Patients", "DISTINCTCOUNT(visits[patient_id])", "#,0"),
    ("Avg Rating", "AVERAGE(visits[satisfaction])", "0.00"),
    ("Avg Length of Stay", f"CALCULATE(AVERAGE(visits[length_of_stay]), {IP})", "0.0"),
    ("Readmission %", f"DIVIDE(SUM(visits[readmitted_30d]), CALCULATE(COUNTROWS(visits), {IP}))", "0.0%"),
]
tables[0]["measures"] = [{"name": n, "expression": e, "formatString": f} for n, e, f in measures]
date_cols = [{"type": "calculatedTableColumn", "name": n, "dataType": t, "sourceColumn": f"[{n}]", "summarizeBy": "none"}
             for n, t in [("Date", "dateTime"), ("Year", "int64"), ("Month", "string")]]
date_cols[0]["isKey"] = True
tables.append({"name": "Date", "dataCategory": "Time", "columns": date_cols, "partitions": [{
    "name": "Date", "mode": "import", "source": {"type": "calculated", "expression":
    'ADDCOLUMNS(CALENDAR(DATE(2025,1,1), DATE(2026,12,31)), "Year", YEAR([Date]), "Month", FORMAT([Date], "YYYY-MM"))'}}]})
rels = [{"name": f"r{i}", "fromTable": "visits", "fromColumn": fc, "toTable": tt, "toColumn": tc}
        for i, (fc, tt, tc) in enumerate([("patient_id", "patients", "patient_id"),
            ("department_id", "departments", "department_id"), ("doctor_id", "doctors", "doctor_id"),
            ("admit_date", "Date", "Date")])]
dump(SM / "model.bim", {"compatibilityLevel": 1550, "model": {"culture": "en-US",
     "defaultPowerBIDataSourceVersion": "powerBI_V3", "tables": tables, "relationships": rels,
     "annotations": [{"name": "__PBI_TimeIntelligenceEnabled", "value": "0"}]}})
dump(SM / "definition.pbism", {"version": "1.0", "settings": {}})

def visual(vid, vtype, box, roles, title=None):
    """roles: {role: [(table, field, is_measure)]}"""
    x, y, w, h = box
    froms, select, proj = {}, [], {}
    for role, fields in roles.items():
        for t, f, is_m in fields:
            alias = froms.setdefault(t, f"t{len(froms)}")
            ref = f"{t}.{f}"
            select.append({"Measure" if is_m else "Column": {"Expression": {"SourceRef": {"Source": alias}},
                           "Property": f}, "Name": ref})
            proj.setdefault(role, []).append({"queryRef": ref})
    single = {"visualType": vtype, "projections": proj, "prototypeQuery": {"Version": 2,
              "From": [{"Name": a, "Entity": t, "Type": 0} for t, a in froms.items()], "Select": select}}
    if title:
        single["vcObjects"] = {"title": [{"properties": {"text": {"expr": {"Literal": {"Value": f"'{title}'"}}}}}]}
    pos = {"x": x, "y": y, "z": vid, "width": w, "height": h}
    cfg = {"name": f"visual{vid:04d}", "layouts": [{"id": 0, "position": pos}], "singleVisual": single}
    return {**pos, "config": json.dumps(cfg), "filters": "[]"}

M = lambda n: ("visits", n, True)
C = lambda t, c: (t, c, False)
def chart(vid, vtype, box, cat, val, title):
    return visual(vid, vtype, box, {"Category": [cat], "Y": [val]}, title)
def cards(base, names):
    w = 1240 // len(names)
    return [visual(base + i, "card", (20 + i * w, 90, w - 10, 110), {"Values": [M(n)]}) for i, n in enumerate(names)]
def slicer(vid, x, field, title):
    return visual(vid, "slicer", (x, 10, 300, 70), {"Values": [field]}, title)
L, R, TOP, BOT = 20, 645, 215, 465
def box(x, y): return (x, y, 615, 240)

pages = {
 "Overview": [slicer(101, 20, C("Date", "Year"), "Year"), slicer(102, 330, C("patients", "city"), "City"),
    *cards(110, ["Total Visits", "Total Revenue", "Avg Bill", "Avg Rating"]),
    chart(120, "lineChart", box(L, TOP), C("Date", "Month"), M("Total Revenue"), "Monthly revenue"),
    chart(121, "clusteredBarChart", box(R, TOP), C("departments", "department_name"), M("Total Revenue"), "Revenue by department"),
    chart(122, "donutChart", box(L, BOT), C("visits", "visit_type"), M("Total Visits"), "Visits by type"),
    chart(123, "donutChart", box(R, BOT), C("visits", "payment_mode"), M("Total Revenue"), "Revenue by payment mode")],
 "Patients": [slicer(201, 20, C("Date", "Year"), "Year"), *cards(210, ["Unique Patients", "Total Visits", "Avg Bill"]),
    visual(220, "clusteredColumnChart", box(L, TOP), {"Category": [C("patients", "age_group")],
           "Series": [C("patients", "gender")], "Y": [M("Total Visits")]}, "Visits by age and gender"),
    chart(221, "clusteredBarChart", box(R, TOP), C("patients", "city"), M("Unique Patients"), "Patients by city"),
    chart(222, "clusteredBarChart", (20, 465, 1240, 240), C("visits", "diagnosis"), M("Total Visits"), "Visits by diagnosis")],
 "Performance": [slicer(301, 20, C("Date", "Year"), "Year"),
    *cards(310, ["Readmission %", "Avg Length of Stay", "Avg Rating"]),
    visual(320, "pivotTable", box(L, TOP), {"Rows": [C("departments", "department_name")],
           "Values": [M("Total Visits"), M("Total Revenue"), M("Avg Rating")]}, "Department summary"),
    chart(321, "clusteredColumnChart", box(R, TOP), C("departments", "department_name"), M("Readmission %"), "Readmission by department"),
    chart(322, "clusteredBarChart", (20, 465, 1240, 240), C("doctors", "doctor_name"), M("Total Revenue"), "Revenue by doctor")],
}
dump(RP / "report.json", {"config": json.dumps({"version": "5.43", "activeSectionIndex": 0, "themeCollection": {}}),
     "layoutOptimization": 0, "sections": [{"name": f"page{i}", "displayName": n, "displayOption": 1,
     "width": 1280, "height": 720, "ordinal": i, "config": "{}", "filters": "[]", "visualContainers": v}
     for i, (n, v) in enumerate(pages.items())]})
dump(RP / "definition.pbir", {"version": "1.0", "datasetReference": {
     "byPath": {"path": f"../{NAME}.SemanticModel"}, "byConnection": None}})
dump(P / f"{NAME}.pbip", {"version": "1.0", "artifacts": [{"report": {"path": f"{NAME}.Report"}}],
     "settings": {"enableAutoRecovery": True}})

# self-check: har visual ka field model me hona chahiye
have = {f"{t['name']}.{x['name']}" for t in tables for x in t["columns"] + t.get("measures", [])}
used = {s["Name"] for v in pages.values() for c in v for s in json.loads(c["config"])["singleVisual"]["prototypeQuery"]["Select"]}
assert not used - have, used - have
print("PBIP ready")
