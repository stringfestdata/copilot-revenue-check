# What drove June’s revenue variance?

Ask Excel Copilot a question in the pane. The skill picks the drivers, writes a short explanation and shows the source calculations. Ask for JSON when you need a consistent record. A separate check can compare that record with your saved workbook down to the penny.

## Try it in Excel

1. [Download and extract the ZIP](https://github.com/stringfestdata/copilot-revenue-check/archive/refs/heads/main.zip). Open a working copy of [revenue-review.xlsx](revenue-review.xlsx) in Excel for Microsoft 365. Use the **Review** sheet. The example uses fictional restaurant sales in US dollars.
2. In Excel’s Copilot pane, open **Settings → Manage plugins → Custom skills**. Create the OneDrive folder if needed. Select **Open skills folder** and copy just the entire [explain-revenue](explain-revenue) folder there, including [SKILL.md](explain-revenue/SKILL.md) and [scripts/variance.py](explain-revenue/scripts/variance.py). See [Microsoft’s setup guide](https://support.microsoft.com/en-us/excel/copilot/copilot-in-excel-skills).
3. Refresh and enable **explain-revenue**. If you used the earlier **check-revenue-note** exercise, turn that skill off. Start a fresh conversation. Type `@` and select **explain-revenue** or select **Try it** beside the skill. Type the rest of the question after the skill name.

> @explain-revenue What drove June’s variance? Write a short update for the owner and show the numbers.

![Original Excel sales table showing G11 and its formula](images/excel-june-revenue.png)

June closed $5,000.37 ahead. Counter contributed $5,000.00. Delivery and Events offset each other.

### Same total, different story

In the original category order, change only D9:D11 to 60000, 28000 and 37000. Ask the same question again, then try this follow-up.

> @explain-revenue How did we finish ahead when Delivery fell $8,000 short of budget?

Events beat plan by $13,000.00. Delivery missed by $8,000.00. The six remaining rows contributed $0.37 combined. The three amounts sum to G11.

![The same total after the mix changes, with C11 and D11 selected](images/excel-events-variance.png)

### Request the structured output

> Run the explain-revenue Python script for this question and return only its seven-field JSON report. If Python cannot run, say so.

Here are excerpts from the two Excel responses. The wording may vary.

<img src="images/copilot-events-answer.png" width="355" alt="Question and opening of the answer in the Copilot pane"> <img src="images/copilot-json-report.png" width="355" alt="Excel chat showing the JSON reply with the source cells">

The [schema](report.schema.json) specifies seven fields. All money fields use **integer cents**. The prose uses dollars. A driver’s signed variance is Actual minus Budget. The sum of `drivers[].variance_cents` plus `other_cents` must equal `variance_cents`. Source addresses reflect the current worksheet order.

- [original-report.json](original-report.json) matches the downloaded workbook. [events-report.json](events-report.json) transcribes the JSON shown in the second screenshot, with indentation added. It matches the workbook **after** the three edits.
- [prompts.txt](prompts.txt) includes a third test. The question assumes two things that the numbers contradict. June actually finishes $2,999.63 below budget, and Delivery beats plan by $4,000.00.
- The skill asks Copilot to run the bundled Python. A skill badge or valid JSON alone cannot establish that it did. If Python is unavailable, use the worksheet comparison. G9 is budget, G10 is sales and G11 is the difference. Match each claim to columns C and D in the named row.

## Reproduce the arithmetic locally

With Python 3, run `python try_it.py` from this folder. No extra packages are needed. It uses fixed snapshots and example wording to demonstrate three reports and a deliberate one-cent failure. In Excel, Copilot chooses the words and drivers for each question.

For an independent comparison with a saved workbook, install openpyxl and run the following commands in this folder. The first check uses the unchanged download.

```sh
python -m pip install openpyxl
python verify.py revenue-review.xlsx original-report.json
```

Save a copy in Excel after changing D9:D11 as above. If you named it `changed.xlsx`, run `python verify.py changed.xlsx events-report.json`. To check your own run, save only the JSON object as UTF-8 text in `reply.json` and substitute that file. Remove any Markdown fences. Recalculate and save in Excel before checking. Keep the same sort order.

[verify.py](verify.py) reads the saved rows and cached totals. It checks the seven fields, signed differences, cell addresses and the set of dollar amounts in the summary. It exits with an error on a mismatch. Try changing `other_cents` from 37 to 36. The value still fits the schema, but the workbook comparison fails.

**Read the sentences too.** The check cannot determine whether a writer swapped two subjects or invented a reason for weak sales. Matching the workbook also cannot establish whether the sales entered in it are correct.
