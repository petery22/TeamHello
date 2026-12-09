#this is supposed to run the whole project from start to finish, one step at a time.
#Each step is its own script and if one fails, the workflow stops.

import subprocess
import sys

#the scripts to run, in order
STEPS = [
    ("Acquire data and verify checksums", "scripts/download_data.py"),
    ("Profile raw data completeness", "scripts/assess_data.py"),
    ("Clean and normalize the data", "scripts/clean_data.py"),
    ("Assess data quality before integration", "scripts/assess_quality.py"),
    ("Integrate artists across museums", "scripts/merge_data.py"),
    ("Assess data quality after integration", "scripts/assess_integration.py"),
    ("Analyze overlap and create visualization", "scripts/analyze_data.py"),
]

#run each script one at a time and stop if it fails
for number, (description, script) in enumerate(STEPS, start=1):
    print(f"\n=== Step {number} of {len(STEPS)}: {description} ({script}) ===")
    result = subprocess.run([sys.executable, script])
    if result.returncode != 0:
        sys.exit(f"\nWorkflow stopped: {script} failed.")


print("\nWorkflow complete. Results are in results/ and visualizations/")