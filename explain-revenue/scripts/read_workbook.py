"""Read the saved June workbook without editing Excel.

Optional exercise from the download folder, after installing openpyxl:
    python explain-revenue/scripts/read_workbook.py revenue-review.xlsx

In Excel, Copilot can pass the table and totals to variance.py directly.
This file gives us a second way to get the inputs, from the saved .xlsx.
It never asks a language model to copy numbers out of a screenshot.
"""

import json
import sys

from variance import worksheet_facts


def workbook_inputs(filename):
    # The optional file reader needs openpyxl. The calculations in variance.py
    # use only Python's standard library, so they also work without this package.
    from openpyxl import load_workbook

    # data_only=True reads the results of the formulas last saved by Excel.
    # openpyxl cannot recalculate a formula. Save after making any changes.
    book = load_workbook(filename, data_only=True)
    try:
        sheet = book["Review"]

        # An Excel table has a name and a range. Use the range Excel reports
        # for tblRevenue so that adding a category extends the rows we read.
        # Do not include the totals to its right as another source of sales.
        table = sheet.tables["tblRevenue"]
        values = [[cell.value for cell in row] for row in sheet[table.ref]]

        # The addresses in variance.py assume headers in row 8 and data
        # starting in row 9. Check the labels before using column positions.
        if (not table.ref.startswith("B8:D") or table.totalsRowCount
                or table.totalsRowShown or values[0] != ["Category", "Budget", "Actual"]):
            raise ValueError("Expected Category, Budget and Actual starting at B8.")

        # Skip only the headers. Keep the original order of every data row,
        # including any rows hidden by an Excel filter.
        rows = values[1:]

        # These values must come from the three Excel cells. Computing them
        # here from rows would make a comparison with the same rows useless.
        totals = [sheet[cell].value for cell in ("G9", "G10", "G11")]
        if None in totals:
            raise ValueError("Recalculate and save the workbook in Excel.")
        return rows, totals
    finally:
        book.close()


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Supply the path to the saved .xlsx workbook.")
    try:
        rows, totals = workbook_inputs(sys.argv[1])
        facts = worksheet_facts(rows, totals)
    except (OSError, ValueError, KeyError, ImportError) as error:
        sys.exit(f"REVIEW | {error}")
    # Indentation just makes the labels and dollar amounts easier to read.
    print(json.dumps(facts, indent=2))
