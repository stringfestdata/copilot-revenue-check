"""Compare a Copilot JSON response with a saved copy of the exercise workbook.

Use: python verify.py revenue-review.xlsx reply.json
Requires openpyxl. The script reads the saved file without changing it.
"""

from collections import Counter
from pathlib import Path
import json
import re
import sys

from openpyxl import load_workbook

sys.path.insert(0, str(Path(__file__).parent / "explain-revenue" / "scripts"))
from variance import money, reconcile


def workbook_inputs(filename):
    # data_only reads the results Excel saved for the three formulas.
    # If they are missing, recalculate and save in Excel before comparing.
    book = load_workbook(filename, data_only=True)
    try:
        sheet = book["Review"]
        table = sheet.tables["tblRevenue"]
        values = [[c.value for c in row] for row in sheet[table.ref]]
        if (not table.ref.startswith("B8:D") or table.totalsRowCount
                or values[0] != ["Category", "Budget", "Actual"]):
            raise ValueError("Expected Category, Budget and Actual starting at B8.")
        totals = [sheet[f"G{i}"].value for i in (9, 10, 11)]
        if None in totals:
            raise ValueError("Recalculate and save the workbook in Excel.")
        return values[1:], totals
    finally:
        book.close()


def verify(rows, totals, reply):
    # Re-read each selected category by name using the saved file.
    # Comparing serialized objects also catches 37.0 or true in an integer
    # field and unexpected keys. JSON key order and whitespace don't matter.
    plan, sales, data = reconcile(rows, totals)
    net = sales - plan
    if not isinstance(reply, dict) or not isinstance(reply.get("drivers"), list):
        raise ValueError("Expected a report object with a drivers array.")
    selected = [d["category"] for d in reply["drivers"]]
    if len(set(selected)) != len(selected):
        raise ValueError("Duplicate category.")
    drivers = [data[name] for name in selected]
    expected = {
        "budget_cents": plan, "actual_cents": sales, "variance_cents": net,
        "direction": "above" if net > 0 else "below" if net < 0 else "on",
        "drivers": drivers,
        "other_cents": net - sum(d["variance_cents"] for d in drivers),
        "summary": reply["summary"],
    }
    if json.dumps(reply, sort_keys=True) != json.dumps(expected, sort_keys=True):
        raise ValueError("A field, source cell, direction or amount disagrees.")
    # Free wording is fine. Match all formatted dollar amounts as a group.
    # Do not certify what the sentences mean or who each figure describes.
    pattern = re.compile(r"\$[0-9,]+\.[0-9]{2}")
    summary = reply["summary"]
    amounts = [money(d["variance_cents"]) for d in drivers] + [money(net)]
    found = pattern.findall(summary)
    # A writer can repeat a figure. Every expected amount must appear,
    # including ties, and every dollar amount must have a source.
    if (Counter(amounts) - Counter(found) or set(found) - set(amounts)
            or not re.search(r"[A-Za-z]", summary)
            or re.search(r"[\d$%{}]|[+\-−]\s*@|@\w|@\s+(thousand|million|billion)\b",
                         pattern.sub("@", summary), re.I)):
        raise ValueError("Compare the summary amounts with the drivers and G11.")


def unique_keys(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError("Duplicate JSON key.")
    return dict(pairs)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Use: python verify.py revenue-review.xlsx reply.json")
    try:
        reply = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8-sig"),
                           object_pairs_hook=unique_keys)
        verify(*workbook_inputs(sys.argv[1]), reply)
    except (OSError, ValueError, TypeError, KeyError) as exc:
        sys.exit(f"REVIEW | {exc}")
    print("MATCH | Fields, sources and dollar amounts agree. Review the wording.")
