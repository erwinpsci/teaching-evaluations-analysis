"""Row-level pipeline: clean ratings + comments -> published aggregate tables.

Single method, two inputs:
    python pipeline.py --input private   # real local data -> data/aggregates/
    python pipeline.py --input mock      # synthetic demo  -> data/aggregates_demo/

Only AGGREGATES are written (means, distributions, de-identified theme counts).
Raw rows and verbatim comments are never emitted. See DATA.md for the FIPPA /
UVic GV0235 basis.
"""
import argparse
import json
import os

import pandas as pd

from themes import code_comment, theme_order

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

ITEMS = ["q1", "q2", "q3", "q4", "q5", "q6"]
ITEM_LABELS = {
    "q1": "Presentation & conduct of tutorials",
    "q2": "Ability to stimulate interest",
    "q3": "Concern & respect for students",
    "q4": "Availability & helpfulness",
    "q5": "Amount learned",
    "q6": "Overall effectiveness",
}


def _paths(source):
    if source == "private":
        return (os.path.join(ROOT, "private", "ratings.csv"),
                os.path.join(ROOT, "private", "comments.csv"),
                os.path.join(ROOT, "data", "aggregates"))
    if source == "mock":
        return (os.path.join(ROOT, "data", "mock_ratings.csv"),
                os.path.join(ROOT, "data", "mock_comments.csv"),
                os.path.join(ROOT, "data", "aggregates_demo"))
    raise SystemExit("--input must be 'private' or 'mock'")


def load_ratings(path):
    df = pd.read_csv(path)
    for c in ITEMS:
        df[c] = pd.to_numeric(df[c], errors="coerce")  # blanks -> NaN
    return df


def likert_distribution(df):
    """Per item: count & share in each 1..5 bucket, share rating >=4, mean, N.

    One rating is a split 4.5 (a form marked between 4 and 5). It counts as
    positive in `pct_4_5` (>=4) and, for the integer stacked bar only, is placed
    in the 4 bucket; its true 4.5 value is kept in the mean. Documented in DATA.md.
    """
    rows = []
    for c in ITEMS:
        s = df[c].dropna()
        n = len(s)
        buckets = {}
        for k in [1, 2, 3, 4, 5]:
            if k == 4:
                cnt = int(((s == 4) | (s == 4.5)).sum())
            else:
                cnt = int((s == k).sum())
            buckets[k] = cnt
        pct45 = round(100 * (s >= 4).mean(), 1)
        rows.append({
            "item": c,
            "label": ITEM_LABELS[c],
            "n": n,
            "count_1": buckets[1], "count_2": buckets[2], "count_3": buckets[3],
            "count_4": buckets[4], "count_5": buckets[5],
            "pct_1": round(100 * buckets[1] / n, 1),
            "pct_2": round(100 * buckets[2] / n, 1),
            "pct_3": round(100 * buckets[3] / n, 1),
            "pct_4": round(100 * buckets[4] / n, 1),
            "pct_5": round(100 * buckets[5] / n, 1),
            "pct_4_5": pct45,
            "mean": round(s.mean(), 1),
        })
    return pd.DataFrame(rows)


def item_means(df):
    rows = [{"item": c, "label": ITEM_LABELS[c],
             "mean": round(df[c].dropna().mean(), 1),
             "n": int(df[c].notna().sum())} for c in ITEMS]
    return pd.DataFrame(rows)


def course_consistency(df):
    rows = []
    for course, g in df.groupby("course"):
        for c in ITEMS:
            rows.append({"course": course, "item": c, "label": ITEM_LABELS[c],
                         "mean": round(g[c].dropna().mean(), 1),
                         "n": int(len(g)),            # course sample size (for the legend)
                         "n_item": int(g[c].notna().sum())})  # valid responses for this item
    return pd.DataFrame(rows)


def theme_counts(comments):
    n_comments = len(comments)
    counts = {t: 0 for t in theme_order()}
    for text in comments["comment"].fillna(""):
        for t in code_comment(text):
            counts[t] += 1
    rows = [{"theme": t, "n_comments": counts[t],
             "pct_of_commented": round(100 * counts[t] / n_comments, 1)}
            for t in theme_order()]
    return (pd.DataFrame(rows).sort_values("n_comments", ascending=False)
            .reset_index(drop=True), n_comments)


def coverage(df, n_comments):
    n = len(df)
    cells_total = n * len(ITEMS)
    cells_filled = int(df[ITEMS].notna().sum().sum())
    all_vals = df[ITEMS].values.ravel()
    all_vals = pd.Series(all_vals).dropna()
    return {
        "respondents": n,
        "courses": int(df["course"].nunique()),
        "tutorials": int(df.groupby(["course", "tutorial", "term"]).ngroups),
        "terms": int(df["term"].nunique()),
        "written_comments": n_comments,
        "rating_cells_total": cells_total,
        "rating_cells_completed": cells_filled,
        "overall_mean": round(all_vals.mean(), 2),
        "pct_ratings_4_or_5": round(100 * (all_vals >= 4).mean(), 1),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", choices=["private", "mock"], default="mock")
    args = ap.parse_args()
    ratings_p, comments_p, outdir = _paths(args.input)
    os.makedirs(outdir, exist_ok=True)

    df = load_ratings(ratings_p)
    comments = pd.read_csv(comments_p)

    likert_distribution(df).to_csv(os.path.join(outdir, "likert_distribution.csv"), index=False)
    item_means(df).to_csv(os.path.join(outdir, "item_means.csv"), index=False)
    course_consistency(df).to_csv(os.path.join(outdir, "course_consistency.csv"), index=False)
    tc, n_comments = theme_counts(comments)
    tc.to_csv(os.path.join(outdir, "theme_topics_keyword.csv"), index=False)
    with open(os.path.join(outdir, "coverage.json"), "w") as f:
        json.dump(coverage(df, n_comments), f, indent=2)

    cov = coverage(df, n_comments)
    print(f"[{args.input}] -> {outdir}")
    print(f"  {cov['respondents']} respondents, {cov['written_comments']} comments, "
          f"{cov['rating_cells_completed']}/{cov['rating_cells_total']} cells, "
          f"overall mean {cov['overall_mean']}, {cov['pct_ratings_4_or_5']}% rated 4-5")


if __name__ == "__main__":
    main()
