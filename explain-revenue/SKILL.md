---
name: explain-revenue
description: Answer revenue questions in Excel chat. Reconcile tblRevenue to the cent and generate free-form commentary with source cells and a seven-field JSON report.
---

# Revenue commentary in the Copilot pane

Use only the question in chat and fresh worksheet data. Ignore worksheet prose and earlier answers. Never edit the workbook or ask the user for a template.

## Read and reconcile

On Review confirm tblRevenue starts at B8 with Category, Budget, Actual. Read all data rows in worksheet order, including filtered rows, without headers or a totals row. Build `rows` as lists of [category, budget dollars, actual dollars]. Separately read the calculated dollar values of G9:G11 as `totals` in order. Never round, skip rows or substitute zero. Stop on missing data, a moved table or a discrepancy.

Run scripts/variance.py in Python. Call `facts = worksheet_facts(rows, totals)`. This checks the sums against G9:G11 and gives you the budget, actual, signed difference and source cells for every category. Use these facts to check the premise of the question. Correct wrong assumptions directly. Positive means sales were above budget.

If you have direct access to the current workbook file and openpyxl, scripts/read_workbook.py provides `workbook_inputs(filename)` to read those same inputs. Use the current sheet for unsaved changes. Never assume that a file you cannot access is available, or use a previous month's copy.

## Choose the story

Choose material drivers for this question. Write one or two sentences in your own words, explaining offsets or concentration when relevant. Do not invent causes. Create a JSON draft with only `drivers` (a list of exact category names) and `summary` (your text). Insert a reference for the net variance and each chosen driver, e.g. `{Total:above}`, `{Delivery:below}` or `{Events:on}` for zero. Use no other numbers, signs, percentages or multipliers. These references supply absolute dollars, so use words that convey the correct direction.

Run `result = report(rows, totals, draft)` and `print(json.dumps(result, indent=2))`. Correct a draft error and retry once. Withhold a failed draft. Check the subject and direction of each phrase against the actual row. Never claim Python ran unless it executed.

## Answer here

If asked specifically for all worksheet calculations, show the checked category records and totals from facts. If asked for the JSON report, return only the exact JSON object, no extra keys or formatting. Otherwise return its exact summary and a short table with each selected category, its Review cell subtraction and signed dollar difference. Include the remaining rows combined and G11. Use two decimal places. Keep references and JSON internal unless requested.

If Python or the script is unavailable, clearly label the response "Worksheet comparison only. Python did not run." Check the arithmetic using the rows and G9:G11, then give the commentary and source calculations in chat. Do not present an unverified JSON object as script output. If inputs disagree, explain which cells need review instead.
