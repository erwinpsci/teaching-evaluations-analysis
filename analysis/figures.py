"""Render the visual argument from the published aggregates in data/aggregates/.

Three core figures carry the argument:
  1. Likert distribution (primary)   2. Themes in written feedback
  3. Course-consistency dot plot (secondary)   [+ item-means, optional]

Design rules modelled here: takeaway titles, values on the marks, one decimal,
the same 1-5 direction throughout, a colourblind-safe palette with text labels,
and a "how to read" caption on every figure.
"""
import json
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
AGG = os.path.join(ROOT, "data", "aggregates")
FIG = os.path.join(ROOT, "figures")
os.makedirs(FIG, exist_ok=True)

# Colourblind-safe diverging palette (BrBG family): negative -> neutral -> positive
C = {1: "#a6611a", 2: "#dfc27d", 3: "#bdbdbd", 4: "#80cdc1", 5: "#018571"}
LEGEND = {1: "1 Poor", 2: "2 Fair", 3: "3 Good", 4: "4 Very good", 5: "5 Outstanding"}
INK = "#222222"
plt.rcParams.update({
    "font.size": 11, "axes.edgecolor": "#cccccc", "axes.linewidth": 0.8,
    "text.color": INK, "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
    "font.family": "DejaVu Sans", "svg.fonttype": "none",
})


def _cov():
    with open(os.path.join(AGG, "coverage.json")) as f:
        return json.load(f)


def _save(fig, name):
    for ext in ("png", "svg"):
        fig.savefig(os.path.join(FIG, f"{name}.{ext}"), bbox_inches="tight",
                    dpi=160, facecolor="white")
    plt.close(fig)
    print(f"  wrote figures/{name}.png + .svg")


def _title(ax, headline):
    ax.set_title(headline, fontsize=14, fontweight="bold", loc="left", pad=12)


def _caption(fig, sub):
    fig.text(0.01, -0.01, sub, fontsize=9, color="#666666", va="top", ha="left",
             wrap=True)


def fig_likert():
    d = pd.read_csv(os.path.join(AGG, "likert_distribution.csv"))
    d = d.iloc[::-1].reset_index(drop=True)  # first item on top
    fig, ax = plt.subplots(figsize=(9.8, 5.2))
    for i, row in d.iterrows():
        left = 0.0
        for k in (1, 2, 3, 4, 5):  # left-to-right: Poor -> Outstanding
            p = row[f"pct_{k}"]
            ax.barh(i, p, left=left, color=C[k], edgecolor="white", height=0.62)
            if p >= 7:
                ax.text(left + p / 2, i, f"{p:.0f}%", ha="center", va="center",
                        fontsize=8.5, color="white", fontweight="bold")
            left += p
        ax.text(101, i, f"{row['pct_4_5']:.0f}% rated 4-5   (n={int(row['n'])})",
                va="center", fontsize=9, color=INK)
    ax.set_yticks(range(len(d)))
    ax.set_yticklabels([f"{r.label}\n(mean {r['mean']:.1f})" for _, r in d.iterrows()],
                       fontsize=10)
    ax.set_xlim(0, 138)
    ax.set_xticks([0, 25, 50, 75, 100])
    ax.set_xticklabels(["0", "25", "50", "75", "100%"], fontsize=8.5, color="#888")
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.tick_params(axis="y", length=0)
    handles = [plt.Rectangle((0, 0), 1, 1, color=C[k]) for k in (1, 2, 3, 4, 5)]
    ax.legend(handles, [LEGEND[k] for k in (1, 2, 3, 4, 5)], ncol=5,
              loc="lower center", bbox_to_anchor=(0.5, -0.16), frameon=False,
              fontsize=9, handlelength=1.1, columnspacing=1.2)
    _title(ax, "Most responses were 'Very good' or 'Outstanding' on every question")
    _caption(fig, "How to read: each bar is one question, 0-100% of responses ordered "
                  "Poor -> Outstanding. The 4-5 share and valid n are shown at right; lower "
                  "ratings are visible, not hidden.")
    return fig


VAL_COL = {"strength": "#018571", "suggestion": "#d8a657", "mixed": "#9a9a9a"}


def fig_themes():
    d = pd.read_csv(os.path.join(AGG, "theme_valence_counts.csv"))
    d = d.sort_values("strength").reset_index(drop=True)
    cov = _cov()
    fig, ax = plt.subplots(figsize=(9.6, 4.6))
    for y, (_, r) in enumerate(d.iterrows()):
        left = 0
        for v in ("strength", "suggestion", "mixed"):
            n = int(r[v])
            if n:
                ax.barh(y, n, left=left, color=VAL_COL[v], edgecolor="white", height=0.64)
                if n >= 3:
                    ax.text(left + n / 2, y, str(n), ha="center", va="center",
                            color="white", fontsize=8.5, fontweight="bold")
                left += n
        ax.text(left + 0.5, y, f"{int(r['strength'])} praised · {r['pct_strength_of_79']:.0f}%",
                va="center", fontsize=9, color=INK)
    ax.set_yticks(range(len(d)))
    ax.set_yticklabels(d["theme"], fontsize=10)
    ax.set_xlim(0, d["total_mentions"].max() * 1.4)
    ax.set_xticks([])
    for s in ("top", "right", "bottom"):
        ax.spines[s].set_visible(False)
    ax.tick_params(axis="y", length=0)
    handles = [plt.Rectangle((0, 0), 1, 1, color=VAL_COL[v]) for v in ("strength", "suggestion", "mixed")]
    ax.legend(handles, ["praised as a strength", "raised as a suggestion", "mixed"],
              ncol=3, loc="lower center", bbox_to_anchor=(0.5, -0.14), frameon=False, fontsize=9)
    _title(ax, "Discussion facilitation and clear explanations were the primary feedback themes")
    _caption(fig, f"How to read: each of the {cov['written_comments']} written comments was hand-read "
                  "and each theme it raises tagged strength / suggestion / mixed. A comment can raise "
                  "several themes. Suggestions are kept visible.")
    return fig


def fig_course_consistency():
    d = pd.read_csv(os.path.join(AGG, "course_consistency.csv"))
    items = list(dict.fromkeys(d["label"]))  # preserve q1..q6 order
    courses = list(dict.fromkeys(d["course"]))
    ncol = ["#7570b3", "#d95f02", "#1b9e77", "#e7298a"]  # CB-ok qualitative
    fig, ax = plt.subplots(figsize=(9.2, 5.0))
    yidx = {lab: i for i, lab in enumerate(items[::-1])}
    for ci, course in enumerate(courses):
        g = d[d["course"] == course]
        n = int(g["n"].iloc[0])
        ax.scatter(g["mean"], [yidx[l] for l in g["label"]], s=70,
                   color=ncol[ci % len(ncol)], label=f"{course} (n={n})",
                   edgecolor="white", zorder=3)
    ax.set_yticks(range(len(items)))
    ax.set_yticks(list(yidx.values()))
    ax.set_yticklabels(list(yidx.keys()), fontsize=10)
    ax.set_xlim(1, 5.2)
    ax.set_xticks([1, 2, 3, 4, 5])
    ax.set_xlabel("Mean rating (1 Poor – 5 Outstanding)", fontsize=9.5)
    ax.grid(axis="x", color="#eeeeee", zorder=0)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.legend(loc="lower left", frameon=False, fontsize=8.5, ncol=2)
    _title(ax, "Ratings were broadly positive across different course contexts")
    _caption(fig, "How to read: one row per question; each dot is a course average. Courses are "
                  "not ranked - some sections have as few as 2-5 responses.")
    return fig


def fig_item_means():  # optional / secondary
    d = pd.read_csv(os.path.join(AGG, "item_means.csv")).sort_values("mean")
    fig, ax = plt.subplots(figsize=(9.0, 4.0))
    ax.barh(d["label"], d["mean"], color="#80cdc1", height=0.6)
    for y, (_, r) in enumerate(d.iterrows()):
        ax.text(r["mean"] + 0.03, y, f"{r['mean']:.1f}", va="center", fontsize=10)
    ax.set_xlim(1, 5.3)
    ax.set_xticks([1, 2, 3, 4, 5])
    ax.set_xlabel("Mean rating (1 Poor – 5 Outstanding)", fontsize=9.5)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.tick_params(axis="y", length=0)
    _title(ax, "High ratings across presentation, accessibility, and overall effectiveness")
    _caption(fig, "Secondary view. Means hide the spread - see the distribution figure for the full picture.")
    return fig


def main():
    print("Rendering figures from data/aggregates/ ...")
    _save(fig_likert(), "01_likert_distribution")
    _save(fig_themes(), "02_theme_counts")
    _save(fig_course_consistency(), "03_course_consistency")
    _save(fig_item_means(), "04_item_means")


if __name__ == "__main__":
    main()
