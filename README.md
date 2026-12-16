# Check the numbers in a revenue writeup

Extract the files. Open a working copy of `revenue-review.xlsx` in Microsoft 365 Excel with Copilot editing, Custom skills and Python execution available. The data is fictional and uses whole US dollars for one month.

1. Open Copilot's Settings (...) in Excel. Choose **Manage plugins**, then **Custom skills**. Open the skills folder in OneDrive, creating it if prompted.
2. Copy just the entire `check-revenue-note` folder into it. Check that `SKILL.md` and `scripts` are directly inside. Return to Custom skills and refresh. Type @ and select the skill when running the check.
3. On Review, inspect C6 and C7, the JSON in B10, the draft in B13 and the table below. Use prompt 1 in `prompts.txt`. Match each result to the original worksheet. The first note deliberately swaps two amounts.
4. Use prompt 2 to draft a replacement, paste the text into B13 and run prompt 1 again. For further tests see the remaining examples in `prompts.txt`. Rerun after every change.

The checker reads current named cells and the full table. The headline must follow "Revenue was $X, or $Y above budget." It also accepts "below budget" and "on budget" (no gap amount). Add category clauses like "Delivery brought in $X." Join two with "and" or use separate sentences. Enter dollar amounts in whole dollars, without cents or abbreviations.

A FAIL identifies a mismatch. REVIEW means missing evidence, unsupported wording or an input problem. A PASS covers only the claims checked in the supplied snapshot. Inspect the actual text and sources before using any writeup. If the Python tool or script is unavailable, there is no verified result.

[Microsoft's custom skills instructions](https://support.microsoft.com/en-us/excel/copilot/copilot-in-excel-skills)
