"""Check two sentences about a restaurant's revenue using standard Python."""

import re


def check(rows, totals, draft):
    """Print four comparisons, or REVIEW if we can't check the paragraph."""

    # 1. Read the three columns in the same order as the Excel table.
    # For example, ["Delivery", 36000, 40000] means we planned on $36,000
    # and actually sold $40,000. "Brought in" refers to the last number.
    if not isinstance(rows, (list, tuple)) or not rows:
        print("REVIEW | Supply the data rows from tblRevenue.")
        return

    actuals = {}  # A dictionary works like a lookup table keyed by category.
    seen_names = set()
    budget_sum = 0
    for row in rows:
        if not isinstance(row, (list, tuple)) or len(row) != 3:
            print("REVIEW | Each row needs Category, Budget and Actual.")
            return
        category, budget, actual = row

        # A second Delivery row would overwrite the first dictionary entry.
        # casefold() also catches a duplicate spelled "delivery".
        if not isinstance(category, str) or not category.strip():
            print("REVIEW | A category name is missing.")
            return
        if category != category.strip() or category.casefold() in seen_names:
            print("REVIEW | Check spaces or duplicate categories in", category)
            return

        # Use whole dollars. A zero is valid. A blank or text needs review.
        if not all(type(x) is int and x >= 0 for x in (budget, actual)):
            print("REVIEW | Check the dollar inputs for", category)
            return
        seen_names.add(category.casefold())
        budget_sum += budget
        actuals[category] = actual

    # 2. Recalculate Excel's three figures from the rows Copilot supplied.
    # If a row was skipped or a stale value was pasted over a formula,
    # we want to know BEFORE we use these totals to check the paragraph.
    actual_sum = sum(actuals.values())
    expected = [budget_sum, actual_sum, actual_sum - budget_sum]
    if (not isinstance(totals, (list, tuple))
            or not all(type(x) is int for x in totals)
            or list(totals) != expected):
        print("REVIEW | Check G9:G11 against all the data rows.")
        print("Excel supplied", totals, "| Rows imply", expected)
        return

    # Now use Excel's results. The comma in an f-string turns 5000 into
    # 5,000. If the variance is negative, abs() removes the minus sign
    # because "below" already tells the reader which way sales went.
    budget_total, revenue, gap = totals
    if gap > 0:
        variance = f"${gap:,} above budget"
    elif gap < 0:
        variance = f"${abs(gap):,} below budget"
    else:
        variance = "on budget"

    # 3. Find the claims in the ORIGINAL text using a regular expression.
    # Parentheses capture a value. \$ matches a dollar sign, [0-9] a digit
    # and [0-9,]* any remaining digits and commas. The r keeps backslashes
    # intact. The f lets us insert the same money pattern in four places.
    money = r"(\$[0-9][0-9,]*)"
    pattern = (
        rf"Revenue was {money}, "
        rf"(?:or {money} (above|below) budget|right on budget)\. "
        rf"Delivery brought in {money} and Events brought in {money}\."
    )

    # fullmatch checks the entire paragraph. An unfamiliar sentence or an
    # extra claim needs human review. Each \. matches a literal period.
    match = re.fullmatch(pattern, draft) if isinstance(draft, str) else None
    if not match or "Delivery" not in actuals or "Events" not in actuals:
        print("REVIEW | Check the wording and the Delivery and Events rows.")
        return

    # The captures arrive in reading order. With "right on budget" there
    # is no dollar difference or direction, so gap_text will be None.
    sales_text, gap_text, direction, delivery, events = match.groups()
    reported = "on budget"
    if gap_text is not None:
        reported = f"{gap_text} {direction} budget"

    # 4. Check each claim separately. Exact text comparison also catches
    # misplaced commas. A lookup by name still works after a table sort.
    def compare(item, observed, expected):
        result = "PASS" if observed == expected else "FAIL"
        print(item, observed, expected, result, sep=" | ")

    print("Item | Draft | Workbook | Result")
    compare("Revenue", sales_text, f"${revenue:,}")
    compare("Variance", reported, variance)
    compare("Delivery", delivery, f"${actuals['Delivery']:,}")
    compare("Events", events, f"${actuals['Events']:,}")
