# How to check the numbers in an Excel Copilot report

A restaurant expected to bring in $24,000 from events in June. It actually brought in $37,000. If you ask Copilot how much better events did than expected, the answer should be **$13,000**. This exercise shows how to supply that number from Excel while giving Copilot room to write the explanation.

## Open the spreadsheet

1. [Download the ZIP](https://github.com/stringfestdata/copilot-revenue-check/archive/refs/heads/main.zip) and extract it. Open **revenue-review.xlsx** in Excel. You only need this one workbook.
2. On the sheet called **Review**, find **Events** in row 11. Column C shows the budget, or expected sales. Column D shows actual sales. Subtract $24,000 from $37,000 to get $13,000.
3. Look one row up at **Delivery**. Actual sales were $28,000 against a budget of $36,000. That’s $8,000 less than expected. The totals on the right show that the restaurant still brought in $5,000.37 more than planned for the month.

![The June worksheet with the two Events amounts selected](images/excel-events-variance.png)

## Add the skill to Copilot in Excel

A skill is a set of instructions you can use again each month. This one includes a small program that calculates the amounts. You can follow the example without writing code.

1. In Excel for Microsoft 365, open the Copilot pane. Open **Settings** (the three dots), then **Manage plugins**, then **Custom skills**. If you don’t see these options, you can follow along with the screenshots below. [Microsoft’s setup instructions](https://support.microsoft.com/en-us/excel/copilot/copilot-in-excel-skills) explain how to add a skill.
2. Select **Create OneDrive folder** if prompted, then **Open skills folder**. Copy the whole **explain-revenue** folder from the extracted download into that folder. Keep the files inside it together. The workbook stays where you opened it.
3. Back in **Custom skills**, select **Refresh**. Enable **explain-revenue**. If you tried an older exercise called **check-revenue-note**, turn that one off.
4. In a new Copilot chat in Excel, type `@` and choose **explain-revenue**. Ask the question below after the skill name. You can also choose **Try it** next to the skill.

> How did we finish ahead when Delivery fell $8,000 short of budget?

<img src="images/Excel-Copilot-Used-Explain-Revenue.png" width="460" alt="Expanding Completed in 1 step shows Used Explain Revenue above the answer about June sales">

Your wording may vary. In June, events earned $13,000 more than expected. That covered the $8,000 missing from delivery sales. Together, the other six categories brought in $0.37 more than planned. Add those differences and you get the $5,000.37 shown in G11.

In another run, Copilot also showed where the amounts came from.

![Copilot lists the cell addresses and differences for Events, Delivery and the June total](images/Copilot-June-source-cells.png)

## Did Copilot run the Python file?

In my Excel chat, expanding **Completed in 1 step** showed **Used Explain Revenue**. That told me which skill Copilot used. I still wanted to know whether it could run the Python file inside the skill.

I asked a follow-up question, then compared two long strings of letters and numbers. Each is a **fingerprint**. One represents the contents of the Python file. The other represents the calculations for every category and the totals, combined with a one-time piece of text I supplied. I kept the expected answers out of the prompt.

<img src="images/Excel-Copilot-Python-test.png" width="460" alt="Copilot reports a $13,000 Events variance, followed by a fingerprint of the calculations and one of variance.py">

Both matched the values I calculated separately from the saved workbook and the script. Copilot said it copied the cell values into the Python call. Reading the saved file separately let me check that step, too.

That gives me good evidence for the calculation in the **follow-up**. The fingerprints can’t tell us which steps Copilot took for the first answer or whether it used the script to put the amounts into that paragraph.

### Repeat the test if you use Python

1. Open the downloaded workbook in Excel and ask the first question above using the skill. If you make changes, recalculate and save before testing.
2. In a terminal in the extracted folder, run `python -m pip install openpyxl`, then `python check_run.py`. The [small test program](check_run.py) reads the saved workbook and prints two fingerprints followed by a prompt.
3. Paste only the prompt into the same Copilot chat. Compare both full strings. The program generates a new piece of text each time, so expect a different result from the screenshot.
4. If the results differ, first check that the workbook is saved and the skill folder is up to date. Even a change in a file’s line endings affects its fingerprint. If Copilot can’t run the file, you can still check the amounts against the worksheet.

## Where does the $13,000 come from?

[SKILL.md](explain-revenue/SKILL.md) tells Copilot to read the table and the totals, choose which categories explain the result and draft a short answer. [variance.py](explain-revenue/scripts/variance.py) is the Python program. It adds up the rows, compares them with the totals in Excel and supplies the amounts in the draft.

For example, Copilot can write “Events brought in {Events:above} more than expected.” The program checks that sales exceeded the budget for Events. It replaces the braces and their contents with **$13,000.00**. If a draft supplies a dollar figure directly or asks for a shortfall in Events, the program rejects it.

[See what Python calculated for every row of the download](june-calculations.json). This JSON file uses labels to keep each category’s budget, sales, difference and source cells together. You can read the figures in dollars right on GitHub. The script uses whole cents for arithmetic.

For the separate report that includes the written explanation and selected categories, ask this in the same chat.

> Run the explain-revenue Python script for this question and return only its seven-field JSON report. If Python cannot run, say so.

Here’s the part about Events in the [saved response](events-report.json). This version stores the difference in cents.

```json
{
  "category": "Events",
  "variance_cents": 1300000,
  "source": "Review!D11 - Review!C11"
}
```

The program uses whole cents, so 1,300,000 cents means $13,000.00. The source tells you where to check the calculation on the Review sheet. Subtract the budget in C11 from sales in D11.

[See the original JSON response in the Excel pane](images/copilot-json-report.png). The copy in `events-report.json` adds line breaks for readability. The screenshot shows the earlier Excel run. The downloadable skill now adds the labeled worksheet records and a reader for saved files. It uses the same calculations. The [report format](report.schema.json) describes all seven fields.

[Copilot’s available tools determine whether it can run Python](https://support.microsoft.com/en-us/excel/copilot/frequently-asked-questions-about-copilot-in-excel). The skill name in the chat alone doesn’t prove the script ran. If Python isn’t available, the skill asks Copilot to say so. Use the worksheet to check the amounts yourself.

## What happens if a row goes missing?

I deliberately left Delivery out of the rows I gave Python. The Excel formulas still counted all eight rows. Without the $8,000 shortfall, the seven rows made June look $13,000.37 ahead. The script stopped when it compared those figures with the totals in G9:G11. Putting Delivery back brought the difference down to $5,000.37, exactly what Excel showed.

![Sales above budget with seven rows and with all eight rows](images/June-sales-check.png)

You can repeat this test with the first example in `try_it.py` below.

## Optional Python checks

If you have Python 3 installed, open a terminal in the extracted folder. Use `python try_it.py` for examples that work without installing any extra packages. The program uses saved rows and draft sentences to show how it fills in the amounts. It doesn’t contact Copilot.

[read_workbook.py](explain-revenue/scripts/read_workbook.py) reads the Excel file directly. It checks the table name, headings and starting cell, then reads each row and the three totals from the saved file. Copilot can pass the rows and totals to the same calculation code through Excel when a file path is unavailable.

The following commands install the Excel file reader, show the calculations for all eight categories and compare the saved response with the workbook, in that order.

```sh
python -m pip install openpyxl
python explain-revenue/scripts/read_workbook.py revenue-review.xlsx
python verify.py revenue-review.xlsx events-report.json
```

The last command should print **MATCH**. To try an error, make a copy of `events-report.json` called `test.json`. In the summary sentence change just **$13,000.00** to **$37,000.00**. Run `python verify.py revenue-review.xlsx test.json`. You should see **REVIEW**.

For your own result, save the JSON from chat as plain text in `reply.json`. Include only the opening brace through the closing brace. Recalculate and save your workbook in Excel, then replace `events-report.json` in the command with `reply.json`.

[verify.py](verify.py) opens the saved file, recalculates the differences and compares the amounts and cell references. It checks which dollar amounts appear in the paragraph. Read the sentence yourself to confirm it gives each amount to the right category and describes the direction correctly.

## Optional practice

[More questions to ask](prompts.txt) include a way to change the sales figures and see how the explanation changes. The [second example](original-report.json) and [worksheet screenshot](images/excel-june-revenue.png) apply only after the optional edits in that file.
