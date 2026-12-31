import subprocess, sys
from pathlib import Path
root = Path(__file__).resolve().parent
for script in ["generate_data", "clean_data", "run_sql", "analysis", "excel_report", "dashboard", "build_pbip"]:
    subprocess.run([sys.executable, str(root / "src" / f"{script}.py")], check=True)
print("\nSab ho gaya. 'outputs' folder dekho.")
