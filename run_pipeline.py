import subprocess
import sys

# the order matters: load first, then drift checks, then the report
steps = ["step6_incremental.py", "step7_drift.py", "step5_report.py"]

for step in steps:
    print(f"--- running {step} ---")
    result = subprocess.run([sys.executable, step])  # sys.executable = the python from our .venv
    if result.returncode != 0:                       # non-zero means the step crashed
        print(f"{step} failed, stopping here")
        sys.exit(1)

print("--- pipeline finished ---")
