"""Optional follow-up for the June exercise. Run from the download folder.

    python -m pip install openpyxl
    python check_run.py

Nothing is sent to Copilot. Copy only the prompt printed at the end.
"""
import hashlib
import json
from pathlib import Path
import secrets
import sys

# Use exactly the two files from the skill you copied into Excel.
folder = Path(__file__).resolve().parent
scripts = folder / "explain-revenue" / "scripts"
sys.path.insert(0, str(scripts))
from read_workbook import workbook_inputs
from variance import worksheet_facts


def check(workbook, tag):
    # Our side of the test reads the saved workbook directly. That gives us
    # figures to compare with the ones Copilot read from the open sheet.
    rows, totals = workbook_inputs(workbook)
    facts = worksheet_facts(rows, totals)

    # Even an extra space changes a fingerprint. Agree on one way to turn
    # the results into text, keeping the categories in worksheet order.
    text = json.dumps(facts, sort_keys=True, separators=(",", ":"))

    # A fresh tag makes a result from an earlier chat useless for this run.
    # The other fingerprint covers the exact file, including its line endings.
    result_id = hashlib.sha256((tag + text).encode()).hexdigest()
    script_id = hashlib.sha256((scripts / "variance.py").read_bytes()).hexdigest()
    return result_id, script_id


if __name__ == "__main__":
    tag = "june-" + secrets.token_hex(16) + "|"
    try:
        result, script = check(folder / "revenue-review.xlsx", tag)
    except (ImportError, OSError, KeyError, ValueError) as error:
        sys.exit(f"Could not check the saved workbook. {error}")

    # Compare both full strings yourself. Keep the answers out of the prompt.
    print("Keep these values for comparison on your computer.")
    print("Calculation results", result)
    print("Python file        ", script)
    print()
    print("Copy only the text below this line into the same Excel chat.")
    print("-----------------------------------------------------------")
    print(f"""Please leave the workbook unchanged. Use Python to load the actual
scripts/variance.py from the explain-revenue skill. If you cannot run
that file, stop and say why. Do not recreate the script. Read all rows
of Review's tblRevenue in order and the three totals in G9:G11 separately.
Call facts = worksheet_facts(rows, totals). Show the Events calculation
and both complete fingerprints. Use this exact code for the first one:
import hashlib, json
print(hashlib.sha256(('{tag}'+json.dumps(facts,sort_keys=True,separators=(',',':'))).encode()).hexdigest())
For the second one, print the SHA-256 of the exact variance.py file bytes.""")
