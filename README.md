# Check a revenue writeup in Excel

Can you spot two errors in this paragraph? Delivery and Events add up to $60,000 in both columns.

![The draft quotes $36,000 and $24,000 from the Budget column. Actual sales were $40,000 and $20,000.](images/june-revenue-budget-actual.png)

Open a working copy of **revenue-review.xlsx** in OneDrive. The **Review** worksheet contains fictional June 2026 sales in whole US dollars. Only **tblRevenue** contains source data. The draft in **B6** is text to check. It deliberately uses the wrong column.

## Run the check with Copilot

You need Excel for Microsoft 365 with workbook editing, Custom skills and a Copilot session that can execute the supplied Python script.

1. In the Copilot pane, open **Settings (…) → Manage plugins → Custom skills**. Create the OneDrive folder if prompted, then open the skills folder. See [Microsoft's instructions](https://support.microsoft.com/en-us/excel/copilot/copilot-in-excel-skills).
2. Copy the entire **check-revenue-note** folder there. Its name must match the name in [SKILL.md](check-revenue-note/SKILL.md). Keep **scripts** alongside that file. Refresh Custom skills and enable the skill.
3. Type `@`, select `check-revenue-note` and use the rest of prompt 1 in [prompts.txt](prompts.txt). Check the echoed draft, rows and totals against the sheet. If Python did not run, the numbers have not been checked.
4. Use prompt 2 to write a replacement. Select B6, paste just the two sentences into the formula bar, press Enter and rerun prompt 1.

| Item | Original draft | Workbook | Result |
| --- | --- | --- | --- |
| Revenue | $125,000 | $125,000 | PASS |
| Variance | $5,000 above budget | $5,000 above budget | PASS |
| Delivery | $36,000 | $40,000 | FAIL |
| Events | $24,000 | $20,000 | FAIL |

## Where the numbers come from

The table starts at B8. G9 sums **Budget**, G10 sums **Actual**, and G11 subtracts G9 from G10. These totals cover all the data rows, including filtered rows. The paragraph stays put when the numbers change.

![Excel outlines the Actual column when you edit the SUM formula in G10.](images/excel-sum-revenue-actual.png)

The [Python function](check-revenue-note/scripts/check_note.py) first checks that the rows and calculated totals it received agree. It compares each claim with the relevant total or category. A **FAIL** means a claim differs from the expected text, including dollar formatting. A **REVIEW** means the inputs or wording prevented the check. It cannot validate the source records or explain why sales changed.

### Try the two changes

Start with the [corrected draft](images/corrected-revenue-draft.png) from prompts.txt. All four results should be PASS. Use the original row order for the cell references below.

- Change the Delivery **budget** in C10 to 37000. [The variance falls to $4,000](images/delivery-budget-variance.png) and only Variance fails. Restore C10 to 36000.
- Set the **actuals** in D10 and D11 to 37500 and 22500. Revenue and variance still pass, but both category amounts fail until you [update the paragraph](images/reclassified-delivery-order.png).

## Try the same Python function locally

From the **check-revenue-note/scripts** folder, run the following in Python 3.9 or later. This example supplies a snapshot of the original Excel inputs. It does not open the workbook. No additional packages are required.

```python
from check_note import check

rows = [
    ["Counter", 60000, 65000],
    ["Delivery", 36000, 40000],
    ["Events", 24000, 20000],
]
totals = [120000, 125000, 5000]  # G9, G10, G11
draft = (
    "Revenue was $125,000, or $5,000 above budget. "
    "Delivery brought in $36,000 and Events brought in $24,000."
)
check(rows, totals, draft)
```

Use one row per category, nonnegative whole-dollar inputs and the two-sentence template in prompts.txt. The first sentence can say **above budget**, **below budget** or **right on budget**. New rows contribute to both totals. The second sentence specifically checks Delivery and Events.
