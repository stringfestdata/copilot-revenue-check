# Write and check monthly variance commentary in Excel

A restaurant budgeted $120,000 and sold $125,000. What would you tell the owner? Try the same request twice. You can change the story without moving either total.

[Download the exercise](https://github.com/stringfestdata/copilot-revenue-check/archive/refs/heads/main.zip) · [Prompts](prompts.txt) · [Skill](check-revenue-note/SKILL.md) · [Commented Python](check-revenue-note/scripts/check_note.py)

## One prompt for the owner’s note

Extract the ZIP and open a working copy of **revenue-review.xlsx** in OneDrive. On **Review**, **tblRevenue** is the only source table. G9 sums Budget, G10 sums Actual and G11 subtracts G9 from G10. B6 contains an intentionally flawed note for a separate review exercise. A new draft ignores it.

![Editing G10 in Excel outlines the Actual column.](images/excel-sum-revenue-actual.png)

For an Excel Copilot session with Custom skills and Python execution, open **Settings (…) → Manage plugins → Custom skills**. Create the OneDrive folder if prompted. Open the skills folder and copy in the complete **check-revenue-note** folder. If you installed the earlier version, update both SKILL.md and scripts/check_note.py together. Refresh and enable the skill. See [Microsoft’s setup guide](https://support.microsoft.com/en-us/excel/copilot/copilot-in-excel-skills).

Type @, select the skill and add the rest of this request.

> @check-revenue-note Write a short variance commentary for the restaurant owner. What would I miss if I looked only at total revenue? Pick the comparisons that matter this month. Run the saved Python script, show the figures behind the note and give me its exact final wording. Leave the worksheet alone.

Copilot chooses what deserves attention. Python checks the rows against G9:G11, looks up each requested figure and stops if a claimed gain is a loss. Read the printed evidence against the sheet. If Python didn't run, treat the note as unchecked.

## Try two sales mixes

Use the original row order. After the first run, paste just the commentary into B6 using the formula bar. Change the three Actual cells to the last column below. Rerun the same writing prompt. This is a what-if for June, with no historical comparison.

| Category | Budget | Original actual | What-if actual |
| --- | ---: | ---: | ---: |
| Counter (D9) | $60,000 | $65,000 | $60,000 |
| Delivery (D10) | $36,000 | $40,000 | $28,000 |
| Events (D11) | $24,000 | $20,000 | $37,000 |
| **Total** | **$120,000** | **$125,000** | **$125,000** |

These illustrations use two example drafts supplied to the Python script. A live model can choose different words and comparisons.

**Original figures.** Counter accounts for the whole net gain. Delivery and Events offset each other.

![The note highlights Counter and the offsetting $4,000 differences.](images/june-variance-commentary.png)

**Different mix.** Events beats budget by $13,000 and covers an $8,000 shortfall in Delivery. Counter is on plan.

![The same $125,000 revenue now calls for an explanation about Events and Delivery.](images/alternate-variance-commentary.png)

## Check yesterday’s draft

Use the second prompt in [prompts.txt](prompts.txt) to review the old words in B6 before you replace them.

> @check-revenue-note Check the existing note in B6 exactly as written against the current workbook. Show the original, what you understood each figure to mean and the Python results. Do not rewrite it or change the worksheet.

Reopen a fresh copy to try the planted mistake. The note quotes $36,000 and $24,000 as sales, even though they came from Budget.

![The two wrong amounts add to the same $60,000 as the actual sales.](images/june-revenue-budget-actual.png)

| Reference | Note | Excel | Result |
| --- | ---: | ---: | --- |
| Overall actual | $125,000 | $125,000 | PASS |
| Overall above | $5,000 | $5,000 | PASS |
| Delivery actual | $36,000 | $40,000 | FAIL |
| Events actual | $24,000 | $20,000 | FAIL |

Optional test cases in prompts.txt use a [corrected note](images/corrected-revenue-draft.png), a [budget change](images/delivery-budget-variance.png) and a [reclassified order](images/reclassified-delivery-order.png).

## What Python checks

Copilot puts a reference where each amount belongs in its working copy. For example, `{Events:above}` requests Actual minus Budget for Events. The script checks the direction and supplies the dollars. For an existing paragraph it requires the words outside the amounts to stay identical, then compares each original figure with the requested value. A PASS is only as good as the category and measure selected. Check the references against the wording, particularly when two amounts are equal.

This example uses whole-dollar sales, budgets and variances. Extra digits, percentages or unfamiliar references require review. With a zero difference, the writer can say “on budget” after checking equality. The code does not validate that unnumbered statement, the cause of a variance, the importance of a category or the underlying sales records.

## Try it locally

From the extracted folder, run `python try_it.py` with Python 3.9 or newer. It uses only the standard library, two snapshots and sample prose. It does not open Excel or call Copilot. The examples generate two notes, withhold a stale draft and catch both incorrect category figures in the original B6.
