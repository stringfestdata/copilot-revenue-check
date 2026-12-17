"""Put verified whole dollars in a new note, or check an existing one."""

import re

# The words can change freely. A reference identifies just one figure.
# {Events:below} asks how far Events missed budget. * means all categories.
REF = re.compile(r"\{([^{}:]+):(budget|actual|above|below)\}")
USD = re.compile(r"\$(?:[1-9][0-9]{0,2}(?:,[0-9]{3})+|0|[1-9][0-9]*)(?!\w|[.,]\d)")


def check(rows, totals, note, original=None):
    """Print the evidence. Release new copy only if every reference works."""

    # 1. Make a lookup from the three columns of tblRevenue. For example,
    #    data["Events"] is (24000, 20000) in June. Sorting changes nothing.
    #    Reject duplicates before a later row can overwrite an earlier one.
    data = {}
    seen = set()
    if not isinstance(rows, (list, tuple)) or not rows:
        print("REVIEW | Supply all the data rows.")
        return
    for row in rows:
        if not isinstance(row, (list, tuple)) or len(row) != 3:
            print("REVIEW | Expected Category, Budget and Actual.")
            return
        name, budget, actual = row
        if (not isinstance(name, str) or not name.strip() or name != name.strip()
                or name == "*" or name.casefold() in seen):
            print("REVIEW | Check category names, spaces and duplicates.")
            return
        if any(type(x) is not int or x < 0 for x in (budget, actual)):
            print("REVIEW | Check whole-dollar inputs for", name)
            return
        data[name] = (budget, actual)
        seen.add(name.casefold())

    # 2. Cross-check Excel's formulas against the supplied rows. Stop if
    #    a stale total or a missing row makes the two sources disagree.
    planned = sum(b for b, a in data.values())
    sold = sum(a for b, a in data.values())
    if (not isinstance(totals, (list, tuple))
            or any(type(x) is not int for x in totals)
            or list(totals) != [planned, sold, sold - planned]):
        print("REVIEW | Reconcile G9:G11 with the table.")
        return
    data["*"] = (totals[0], totals[1])

    # 3. Separate the words from the references. No dollar figures can be
    #    typed directly into the copy. Flag extra digits, unknown fields,
    #    percentages and abbreviations that this exercise cannot check.
    if not isinstance(note, str):
        print("REVIEW | Supply the note with references.")
        return
    refs = REF.findall(note)
    words = REF.sub("@", note)
    if (not refs or "@" in note or re.search(r"[{}$\d%]", words)
            or re.search(r"[+−-]\s*@|\(\s*@|@\w|@\s+(thousand|million|billion)\b",
                         words, re.I)):
        print("REVIEW | Use one reference per whole-dollar figure.")
        return

    # For a review, remove only the dollar figures from the original.
    # Both versions must leave EXACTLY the same words in the same order.
    # This catches an omitted number or a quiet rewrite of a sentence.
    if original is not None:
        if (not isinstance(original, str) or "@" in original
                or USD.sub("@", original) != words):
            print("REVIEW | Replace only the original dollar figures.")
            return
        amounts = USD.findall(original)

    # 4. Read each reference from left to right. A positive difference is
    #    favorable for revenue. For a shortfall, reverse the subtraction.
    #    Asking for 'above' when Events missed plan must stop a new note,
    #    even if the absolute difference happens to be exactly right.
    values = []
    if original is None:
        print("Reference | Budget | Actual | Used")
    else:
        print("Reference | Note | Excel | Result")
    for i, (name, field) in enumerate(refs):
        if name not in data:
            print("REVIEW | Unknown category", name)
            return
        budget, actual = data[name]
        gap = actual - budget
        expected = {"actual": actual, "budget": budget,
                    "above": gap, "below": -gap}[field]
        valid = field in ("actual", "budget") or expected > 0
        source = "$" + format(abs(expected), ",")
        if not valid:
            side = "above" if gap > 0 else "below"
            source = source + " " + side if gap else "on budget"

        # For new copy, insert the value straight from the checked data.
        # For an old note, read the actual amount in the original prose.
        shown = source if valid else "withheld"
        if original is not None:
            shown = amounts[i]
            valid = valid and int(shown[1:].replace(",", "")) == expected
        label = ("Overall" if name == "*" else name) + " " + field
        if original is None:
            print(label, f"${budget:,}", f"${actual:,}", shown, sep=" | ")
        else:
            print(label, shown, source, "PASS" if valid else "FAIL", sep=" | ")
        if valid:
            values.append(source)

    # Never print a partial note. A review leaves the original untouched.
    if original is not None:
        return
    if len(values) != len(refs):
        print("REVIEW | Check the direction of the variance. No note released.")
    else:
        numbers = iter(values)
        print("Commentary")
        print(REF.sub(lambda match: next(numbers), note))
