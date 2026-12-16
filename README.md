# Check a revenue writeup in Excel

Use a working copy of `revenue-review.xlsx` in OneDrive. The **Review** sheet contains one month of fictional restaurant sales in whole US dollars. You'll need Microsoft 365 Excel with Copilot, Custom skills and access to Python execution in Copilot.

1. In the Copilot pane, open **Settings (...)**, **Manage plugins**, then **Custom skills**. Create the OneDrive folder if prompted and open the skills folder.
2. Copy the entire `check-revenue-note` folder there. Inside it, `SKILL.md` and the `scripts` folder should be side by side. Refresh Custom skills and enable the skill.
3. In Excel, type `@`, select `check-revenue-note`, and use prompt 1 in `prompts.txt`. The first run should flag Delivery and Events. Use prompt 2 to draft a correction in chat. Paste it into B13 and run the first check again.
4. Try the $2,500 order correction at the end of `prompts.txt`.

The sample expects revenue above budget, one row per category and the exact two-sentence pattern in prompt 2. Use " and " between category phrases. The checker compares the first sentence as a whole and tests the categories mentioned. It can miss omissions. An unfamiliar format can cause FAIL or REVIEW. If Python didn't run, there's no verified result.

[Microsoft's custom skills setup guide](https://support.microsoft.com/en-us/excel/copilot/copilot-in-excel-skills)
