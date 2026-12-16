"""Validate a short revenue note against a fresh Excel snapshot. Standard library only."""
import json
import re
import sys
from pathlib import Path

# All figures in this exercise are nonnegative whole US dollars.
AMOUNT = r"\$((?:[1-9][0-9]{0,2}(?:,[0-9]{3})+|0|[1-9][0-9]*))"
HEADLINE = re.compile(
    rf"(?:Total )?Revenue (?:was|came in at|totaled) {AMOUNT}, (?:or )?"
    rf"(?:{AMOUNT} (above|below) budget|(on budget))", re.I
)
CATEGORY = re.compile(
    rf"(.+?) (?:brought in|generated|accounted for|revenue was) {AMOUNT}", re.I
)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def whole(value, label):
    require(type(value) in (int, float) and 0 <= value < 10**12 and value == int(value),
            f"{label} must be a nonnegative number in whole USD.")
    return int(value)


def no_duplicates(pairs):
    data = {}
    for key, value in pairs:
        require(key not in data, f"Duplicate JSON key: {key}")
        data[key] = value
    return data


def dollars(text):
    return int(text.replace(",", ""))


def check(snapshot):
    """snapshot holds each named value separately, the exact draft and all table rows."""
    require(isinstance(snapshot, dict), "Expected a workbook snapshot.")
    raw = snapshot["ControlJSON"]
    require(isinstance(raw, str), "Read the text in ControlJSON.")
    controls = json.loads(raw, object_pairs_hook=no_duplicates)
    require(isinstance(controls, dict) and set(controls) == {"TotalRevenue", "RevenueBudget"},
            "Expected just TotalRevenue and RevenueBudget in ControlJSON.")
    for name in controls:
        require(whole(controls[name], name) == whole(snapshot[name], name),
                f"ControlJSON differs from the named cell {name}. Recalculate and reread Excel.")

    actual = int(controls["TotalRevenue"])
    budget = int(controls["RevenueBudget"])
    variance = actual - budget
    direction = "above" if variance > 0 else "below" if variance < 0 else "on"

    rows = snapshot["tblRevenue"]
    require(isinstance(rows, list) and rows, "Read every data row of tblRevenue.")
    amounts = {}
    for row in rows:
        require(isinstance(row, dict) and set(row) == {"Category", "Revenue"},
                "Each table row needs Category and Revenue.")
        label = row["Category"]
        require(isinstance(label, str) and label.strip(), "A category is blank.")
        key = label.strip().casefold()
        require(key not in amounts, f"Duplicate category: {label}")
        amounts[key] = whole(row["Revenue"], label)

    draft = snapshot["RevenueDraft"]
    require(isinstance(draft, str) and draft.strip(), "Read the original draft from RevenueDraft.")
    checks = []

    def compare(label, observed, expected):
        checks.append({"item": label, "observed": observed, "expected": expected,
                       "result": "PASS" if observed == expected else "FAIL"})

    def review(claim, issue):
        checks.append({"item": claim, "result": "REVIEW", "reason": issue})

    compare("Category sum vs TotalRevenue", sum(amounts.values()), actual)
    # Only fully recognized sentences count. Never discard extra text to make a claim fit.
    note = " ".join(draft.split())
    if note.endswith("."):
        note = note[:-1]
    sentences = re.split(r"\.\s+", note)
    first = HEADLINE.fullmatch(sentences[0])
    if first:
        total, gap, side, on_budget = first.groups()
        compare("Total revenue", dollars(total), actual)
        compare("Variance amount", 0 if on_budget else dollars(gap), abs(variance))
        compare("Budget direction", "on" if on_budget else side.lower(), direction)
    else:
        review(sentences[0], "Unrecognized revenue and budget sentence.")
    for sentence in sentences[1:]:
        for clause in re.split(r"\s+and\s+", sentence, flags=re.I):
            match = CATEGORY.fullmatch(clause)
            if not match:
                review(clause, "No supported check for this statement.")
                continue
            label, number = match.groups()
            key = label.strip().casefold()
            if key not in amounts:
                review(clause, "No matching category in tblRevenue.")
            else:
                compare(label, dollars(number), amounts[key])

    statuses = {item["result"] for item in checks}
    status = "FAIL" if "FAIL" in statuses else "REVIEW" if "REVIEW" in statuses else "PASS"
    return {"status": status, "controls": controls, "category_count": len(rows),
            "draft": draft, "checks": checks}


def validate(snapshot):
    try:
        return check(snapshot)
    except (ValueError, TypeError, KeyError, OverflowError) as exc:
        return {"status": "REVIEW", "input_error": str(exc)}


if __name__ == "__main__":
    try:
        require(len(sys.argv) == 2, "Supply the snapshot JSON file.")
        text = Path(sys.argv[1]).read_text(encoding="utf-8-sig")
        result = validate(json.loads(text, object_pairs_hook=no_duplicates))
    except (OSError, ValueError) as exc:
        result = {"status": "REVIEW", "input_error": str(exc)}
    print(json.dumps(result, indent=2, ensure_ascii=True))
