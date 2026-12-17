"""Run python try_it.py in the extracted folder. No Excel connection needed."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent / "check-revenue-note" / "scripts"))
from check_note import check

# Two snapshots of ONE table. Both give the same budget, sales and gap.
june = [
    ["Counter", 60000, 65000],
    ["Delivery", 36000, 40000],
    ["Events", 24000, 20000],
]
other_mix = [
    ["Counter", 60000, 60000],
    ["Delivery", 36000, 28000],
    ["Events", 24000, 37000],
]
totals = [120000, 125000, 5000]  # G9, G10, G11

# Two examples of the editorial choices Copilot could make. These are
# hand-written to make the arithmetic reproducible without a live model.
first = (
    "Counter accounted for the entire {Counter:above} gain over budget. "
    "Delivery beat plan by {Delivery:above}, exactly offsetting the "
    "{Events:below} shortfall in Events."
)
second = (
    "How did we finish ahead when Delivery fell {Delivery:below} short "
    "of budget? Events beat plan by {Events:above}."
)

# For an existing note, supply the original as well. Preserve every word
# and replace only the dollar figures with their intended references.
original = (
    "Revenue was $125,000, or $5,000 above budget. "
    "Delivery brought in $36,000 and Events brought in $24,000."
)
labeled = (
    "Revenue was {*:actual}, or {*:above} above budget. "
    "Delivery brought in {Delivery:actual} and Events brought in {Events:actual}."
)

if __name__ == "__main__":
    print("June")
    check(june, totals, first)
    print("\nSame total, different sales mix")
    check(other_mix, totals, second)
    print("\nTry to reuse the June explanation on the second mix")
    check(other_mix, totals, first)
    print("\nReview the existing note in B6")
    check(june, totals, labeled, original)
