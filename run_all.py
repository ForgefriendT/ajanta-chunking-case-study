"""
run_all.py
----------
Runs the whole project in the right order with one command:

    python run_all.py

    Step 1 -> case study calculations   (answers Tasks 85.2, 85.3, 85.5)
    Step 2 -> working chunking demo      (shows Tasks 85.1, 85.4, 85.5 in action)

All results are written to the outputs/ folder.
"""

import runpy

STEP_SCRIPTS_IN_ORDER = [
    "step1_case_study_calculations.py",
    "step2_chunking_demo.py",
]

if __name__ == "__main__":
    for script_name in STEP_SCRIPTS_IN_ORDER:
        print(f"\n>>> Running {script_name}\n")
        runpy.run_path(script_name, run_name="__main__")
    print("\nAll steps finished. Open the outputs/ folder to see every result.")
