import json

def check(control_json, rows, draft):
    # Get the two numbers from B10.
    totals = json.loads(control_json)
    revenue = totals["TotalRevenue"]
    gap = revenue - totals["RevenueBudget"]

    # Use the category name to find its sales.
    sales = dict(rows)
    if gap <= 0 or not sales or len(sales) != len(rows):
        print("REVIEW", "Use a positive variance and one row per category.")
        return

    def compare(item, observed, expected):
        result = "PASS" if observed == expected else "FAIL"
        print(item, observed, expected, result, sep=" | ")

    # Check the table total and the first sentence.
    first, separator, details = draft.removesuffix(".").partition(". ")
    compare("Sales total", sum(sales.values()), revenue)
    expected = f"Revenue was ${revenue:,}, or ${gap:,} above budget"
    compare("First sentence", first, expected)

    # Check each category named in the second sentence.
    for phrase in details.split(" and "):
        name, separator, amount = phrase.partition(" brought in ")
        if name in sales and amount.startswith("$"):
            compare(name, amount, f"${sales[name]:,}")
        else:
            print("REVIEW", phrase, sep=" | ")
