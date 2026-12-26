"""Summarize the tutorial evaluations and draw the chart.

python summarize.py

With the private ratings present, this rebuilds data/ratings_summary.csv first.
Without them, it draws the chart from the published summary.
"""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
PRIVATE = ROOT / "private" / "ratings_all_forms.csv"
SUMMARY = ROOT / "data" / "ratings_summary.csv"
QUESTIONS = {
    "q1": "Presentation and conduct",
    "q2": "Ability to stimulate interest",
    "q3": "Concern and respect",
    "q4": "Availability and helpfulness",
    "q5": "Amount learned",
    "q6": "Overall effectiveness",
}


def summarize():
    rows = list(csv.DictReader(PRIVATE.open(encoding="utf-8")))
    assert len(rows) == 92, f"expected 92 forms, found {len(rows)}"
    with SUMMARY.open("w", newline="", encoding="utf-8") as handle:
        out = csv.writer(handle)
        out.writerow(["question", "answers", "rated_1", "rated_2", "rated_3", "rated_4",
                      "rated_5", "rated_4_or_5", "percent_4_or_5", "mean"])
        for key, label in QUESTIONS.items():
            marks = [float(r[key]) for r in rows if r[key]]  # blanks are excluded
            counts = [sum(int(m) == k for m in marks) for k in range(1, 6)]  # 4.5 counts as 4
            high = counts[3] + counts[4]
            out.writerow([label, len(marks), *counts, high,
                          f"{100 * high / len(marks):.1f}", f"{sum(marks) / len(marks):.2f}"])


def draw():
    rows = list(csv.DictReader(SUMMARY.open(encoding="utf-8")))
    # highest share first; overall effectiveness stays last
    rows = sorted(rows[:5], key=lambda r: -float(r["percent_4_or_5"])) + rows[5:]
    plt.rcParams.update({"font.family": "sans-serif", "font.size": 11, "svg.hashsalt": "evaluations"})
    fig, ax = plt.subplots(figsize=(8, 3.3))
    for i, r in enumerate(rows):
        y, pct = -i - (0.35 if i == 5 else 0), float(r["percent_4_or_5"])
        weight = "bold" if i == 5 else "normal"
        ax.barh(y, 100, height=0.34, color="#e3ebed")
        ax.barh(y, pct, height=0.34, color="#14695f")
        ax.text(-3, y, r["question"], ha="right", va="center", weight=weight)
        ax.text(113, y, f"{r['rated_4_or_5']}/{r['answers']}", ha="right", va="center", color="#666666")
        ax.text(126, y, f"{pct:.0f}%", ha="right", va="center", weight="bold")
    ax.set(xlim=(0, 127), ylim=(-6, 0.6))
    ax.axis("off")
    fig.suptitle("Share of students who gave a rating of 4 or 5 out of 5", x=0.02, ha="left", weight="bold", size=12)
    fig.subplots_adjust(left=0.31, right=0.98, top=0.88, bottom=0.02)
    (ROOT / "figures").mkdir(exist_ok=True)
    fig.savefig(ROOT / "figures" / "student_ratings.png", dpi=200, facecolor="white")


if __name__ == "__main__":
    SUMMARY.parent.mkdir(exist_ok=True)
    if PRIVATE.exists():
        summarize()
    draw()
