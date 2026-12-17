"""Build a JSON report from the Review sheet and Copilot's choice of words."""

from decimal import Decimal, InvalidOperation
import json
import re


def cents(value):
    # Excel gives us dollars. Go through the printed decimal value so that
    # 17517.70 becomes exactly 1751770 cents. Never silently round a third
    # decimal place or interpret a missing value as zero.
    try:
        n = Decimal(str(value)) * 100
    except InvalidOperation:
        raise ValueError(f"Expected dollars, received {value!r}.") from None
    if not n.is_finite() or n != n.to_integral_value() or abs(n) >= 10**15:
        raise ValueError(f"Check the dollar amount {value!r}.")
    return int(n)


def money(n):
    # The signed amount stays in JSON. In the prose, direction comes from
    # the checked reference. Format the magnitude without using a float.
    dollars, pennies = divmod(abs(n), 100)
    return f"${dollars:,}.{pennies:02d}"


def reconcile(rows, totals):
    # The headers of tblRevenue are in B8:D8. Read ALL rows in sheet order.
    # Save the row number with each result so a reader can retrace it even
    # after sorting. A second row with the same name would overwrite data.
    by_name = {}
    seen = {"total"}
    plan = sales = 0
    if not isinstance(rows, (list, tuple)) or not rows:
        raise ValueError("Supply the data rows of tblRevenue.")
    for i, row in enumerate(rows, start=9):
        if not isinstance(row, (list, tuple)) or len(row) != 3:
            raise ValueError(f"Expected Category, Budget, Actual in B{i}:D{i}.")
        name, budget, actual = row
        if (not isinstance(name, str) or not name.strip() or name != name.strip()
                or name.casefold() in seen or re.search(r"[{}:]", name)):
            raise ValueError(f"Check B{i} for a blank, duplicate or reserved name.")
        seen.add(name.casefold())
        b, a = cents(budget), cents(actual)
        if min(b, a) < 0:
            raise ValueError(f"Check negative sales or budget in row {i}.")
        plan += b
        sales += a
        by_name[name] = {"category": name, "variance_cents": a - b,
                         "source": f"Review!D{i} - Review!C{i}"}

    # Compare our sums with three values read separately from Excel.
    # Two wrong rows can cancel, so we will also show individual sources.
    net = sales - plan
    if (not isinstance(totals, (list, tuple))
            or [cents(x) for x in totals] != [plan, sales, net]):
        raise ValueError("G9:G11 disagree with tblRevenue. Check the rows and totals.")
    return plan, sales, by_name


def report(rows, totals, draft):
    # Copilot chooses the drivers and writes the text. Python owns all
    # amounts, the direction and the source addresses in the final JSON.
    plan, sales, data = reconcile(rows, totals)
    net = sales - plan
    if isinstance(draft, str):
        draft = json.loads(draft)
    if not isinstance(draft, dict) or set(draft) != {"drivers", "summary"}:
        raise ValueError("Expected drivers and summary only.")
    names, text = draft["drivers"], draft["summary"]
    if (not isinstance(names, list) or not isinstance(text, str)
            or any(type(k) is not str or k not in data for k in names)
            or len(names) != len(set(names))):
        raise ValueError("Check the driver names against the table.")
    drivers = [data[k] for k in names]
    amounts = {d["category"]: d["variance_cents"] for d in drivers}
    amounts["Total"] = net

    # Match just the references, never a sentence. Events can come first,
    # last or anywhere else. A tie uses {Total:on} or {Category:on}.
    token = re.compile(r"\{([^{}:]+):(above|below|on)\}")
    prose = token.sub("@", text)
    if (re.search(r"[\d$%{}]", prose) or not re.search(r"[a-z]", prose, re.I)
            or re.search(r"[+\-−]\s*@|@\w|@\s+(thousand|million|billion)\b", prose, re.I)):
        raise ValueError("Use references for every dollar figure.")
    if {name for name, _ in token.findall(text)} != set(amounts):
        raise ValueError("Reference Total and exactly the selected drivers.")

    def direction(n):
        return "above" if n > 0 else "below" if n < 0 else "on"

    def fill(match):
        name, requested = match.groups()
        n = amounts[name]
        if direction(n) != requested:
            raise ValueError(f"Wrong direction for {name}.")
        return money(n)

    # The other rows matter too. Keep their signed contribution so that
    # the chosen drivers and everything else add up to G11 to the penny.
    other = sum(d["variance_cents"] for k, d in data.items() if k not in names)
    if sum(d["variance_cents"] for d in drivers) + other != net:
        raise ValueError("The drivers and remaining categories do not reconcile.")
    return {
        "budget_cents": plan,
        "actual_cents": sales,
        "variance_cents": net,
        "direction": direction(net),
        "drivers": drivers,
        "other_cents": other,
        "summary": token.sub(fill, text),
    }
