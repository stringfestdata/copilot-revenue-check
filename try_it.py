"""Run python try_it.py with Python 3. No external packages are required."""

from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path(__file__).parent / "explain-revenue" / "scripts"))
from variance import report

# These are snapshots for a repeatable walkthrough. In Excel, Copilot
# reads the current rows and writes a new draft for the current question.
# Dollar strings preserve the two decimal places for the reader.
original = [
    ["Counter", "60000.00", "65000.00"],
    ["Delivery", "36000.00", "40000.00"],
    ["Events", "24000.00", "20000.00"],
    ["Catering", "28000.00", "28782.65"],
    ["Bar", "18000.00", "17517.70"],
    ["Online pickup", "17000.00", "16185.44"],
    ["Food truck", "12000.00", "12547.18"],
    ["Retail", "5000.00", "4967.40"],
]
alternate = [
    ["Counter", "60000.00", "60000.00"],
    ["Delivery", "36000.00", "28000.00"],
    ["Events", "24000.00", "37000.00"],
    *original[3:],
]
behind = [
    ["Counter", "80000.00", "60000.00"],
    original[1],
    alternate[2],
    *original[3:],
]
totals = ["200000.00", "205000.37", "5000.37"]
behind_totals = ["220000.00", "217000.37", "-2999.63"]

# Only two fields come from the writer. There is no required sentence.
drafts = [
    {
        "drivers": [
            "Counter",
            "Delivery",
            "Events"
        ],
        "summary": "Counter contributed {Counter:above} of June’s {Total:above} gain over budget. Delivery’s {Delivery:above} surplus exactly offset the {Events:below} shortfall in Events."
    },
    {
        "drivers": [
            "Events",
            "Delivery"
        ],
        "summary": "Events beat plan by {Events:above}, more than covering the {Delivery:below} shortfall in Delivery. June closed {Total:above} ahead of budget."
    },
    {
        "drivers": [
            "Counter",
            "Events",
            "Delivery"
        ],
        "summary": "June finished {Total:below} below budget. Events beat plan by {Events:above} and Delivery by {Delivery:above}, but together they couldn’t cover Counter’s {Counter:below} shortfall."
    }
]

if __name__ == "__main__":
    # The download opens to the Events example (called alternate below).
    # Pretend the handoff from Excel omitted Delivery. Leave the three
    # control totals alone, as they came from separate cells on the sheet.
    seven_rows = [row for row in alternate if row[0] != "Delivery"]
    try:
        report(seven_rows, totals, drafts[1])
    except ValueError as error:
        print("Missing Delivery row caught:", error)
    else:
        raise AssertionError("The incomplete table passed the totals check.")

    # A draft must ask for a calculated amount. Even a number that appears
    # in the workbook, such as gross event sales, could be the wrong one.
    incorrect = dict(drafts[1])
    incorrect["summary"] = incorrect["summary"].replace("{Events:above}", "$37,000.00")
    try:
        report(alternate, totals, incorrect)
    except ValueError as error:
        print("Literal amount caught:", error)
    else:
        raise AssertionError("The draft supplied an unchecked dollar amount.")

    # Run the downloaded scenario first, then two other examples.

    for rows, cells, draft in zip([alternate, original, behind],
                                  [totals, totals, behind_totals],
                                  [drafts[1], drafts[0], drafts[2]]):
        print(json.dumps(report(rows, cells, draft), indent=2, ensure_ascii=False))

    # Change only the supplied G11 by one cent. The script should stop.
    try:
        report(alternate, [*totals[:2], "5000.36"], drafts[1])
    except ValueError as error:
        print("Expected rejection:", error)
    else:
        raise AssertionError("A one-cent mismatch escaped the check.")
