"""Author-side verification for the published aggregates.

Run after any change to the pipeline, the private data, or the manual coding, and
before publishing. It checks three things and exits non-zero on any failure:

  1. Reproduction: recomputing from private/ matches the committed pipeline outputs
     in data/aggregates/ exactly (skipped if the private data is not present).
  2. Reconciliation: theme_valence_counts.csv equals a fresh tally of the private
     per-comment coding (skipped if the coding file is not present).
  3. Anchors: the headline numbers in the committed files equal the values the
     README and figures cite.

Public users without the private files still get check 3 (the anchors on the
committed aggregates). Only the author, with private/, gets checks 1 and 2.

    python analysis/verify.py
"""
import collections
import csv
import io
import json
import os

import pandas as pd

import pipeline

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
AGG = os.path.join(ROOT, "data", "aggregates")
PRIV = os.path.join(ROOT, "private")

# Anchors: the numbers the README, figures, and CMC document cite. These are
# checks on the committed files, not constants the code reads.
ANCHOR_COVERAGE = {
    "respondents": 81, "courses": 4, "tutorials": 10, "terms": 4,
    "written_comments": 79, "rating_cells_total": 486,
    "rating_cells_completed": 482, "overall_mean": 4.48,
    "pct_ratings_4_or_5": 90.2,
}
ANCHOR_ITEM_MEAN = {"q1": 4.4, "q2": 4.2, "q3": 4.9, "q4": 4.6, "q5": 4.3, "q6": 4.4}
ANCHOR_ITEM_PCT45 = {"q1": 91.4, "q2": 83.8, "q3": 100.0, "q4": 95.0, "q5": 84.0, "q6": 87.5}
ANCHOR_VALENCE = {  # theme -> (strength, suggestion, mixed)
    "Respectful & supportive": (32, 0, 1),
    "Discussion facilitation": (29, 7, 1),
    "Clear explanations": (24, 10, 10),
    "Helpful & available": (24, 2, 0),
    "Preparation & organization": (16, 2, 3),
    "Useful feedback": (9, 4, 0),
}

fails = []


def check(cond, msg):
    print(("  OK   " if cond else "  FAIL ") + msg)
    if not cond:
        fails.append(msg)


def _csv_bytes(df):
    buf = io.StringIO()
    df.to_csv(buf, index=False)
    return buf.getvalue()


def reproduction():
    print("1. Reproduction (private -> committed aggregates)")
    if not os.path.exists(os.path.join(PRIV, "ratings.csv")):
        print("  SKIP  private/ not present (public checkout)")
        return
    df = pipeline.load_ratings(os.path.join(PRIV, "ratings.csv"))
    comments = pd.read_csv(os.path.join(PRIV, "comments.csv"))
    tc, n_comments = pipeline.theme_counts(comments)
    produced = {
        "likert_distribution.csv": pipeline.likert_distribution(df),
        "item_means.csv": pipeline.item_means(df),
        "course_consistency.csv": pipeline.course_consistency(df),
        "theme_topics_keyword.csv": tc,
    }
    for name, df_out in produced.items():
        committed = open(os.path.join(AGG, name)).read()
        check(_csv_bytes(df_out) == committed, f"{name} reproduces byte-for-byte")
    cov = pipeline.coverage(df, n_comments)
    committed_cov = json.load(open(os.path.join(AGG, "coverage.json")))
    check(cov == committed_cov, "coverage.json reproduces exactly")


def reconciliation():
    print("2. Reconciliation (private coding -> theme_valence_counts.csv)")
    coding = os.path.join(PRIV, "theme_valence_coding.csv")
    if not os.path.exists(coding):
        print("  SKIP  private/theme_valence_coding.csv not present")
        return
    tally = collections.defaultdict(collections.Counter)
    for r in csv.DictReader(open(coding)):
        tally[r["theme"]][r["valence"].strip().lower()] += 1
    pub = {r["theme"]: r for r in csv.DictReader(open(os.path.join(AGG, "theme_valence_counts.csv")))}
    for theme, c in tally.items():
        rec = (c["strength"], c["suggestion"], c["mixed"])
        p = pub.get(theme)
        got = (int(p["strength"]), int(p["suggestion"]), int(p["mixed"])) if p else None
        check(rec == got, f"{theme}: manual coding {rec} == published {got}")


def anchors():
    print("3. Anchors (committed files == cited numbers)")
    cov = json.load(open(os.path.join(AGG, "coverage.json")))
    for k, v in ANCHOR_COVERAGE.items():
        check(cov.get(k) == v, f"coverage {k} == {v}")
    lk = pd.read_csv(os.path.join(AGG, "likert_distribution.csv")).set_index("item")
    for item, m in ANCHOR_ITEM_MEAN.items():
        check(float(lk.loc[item, "mean"]) == m, f"{item} mean == {m}")
    for item, p in ANCHOR_ITEM_PCT45.items():
        check(float(lk.loc[item, "pct_4_5"]) == p, f"{item} pct_4_5 == {p}")
    vc = {r["theme"]: r for r in csv.DictReader(open(os.path.join(AGG, "theme_valence_counts.csv")))}
    for theme, (s, sg, mx) in ANCHOR_VALENCE.items():
        r = vc.get(theme, {})
        got = (int(r.get("strength", -1)), int(r.get("suggestion", -1)), int(r.get("mixed", -1)))
        check(got == (s, sg, mx), f"{theme} valence == {(s, sg, mx)}")


def main():
    reproduction()
    reconciliation()
    anchors()
    print()
    if fails:
        print(f"VERIFY FAILED: {len(fails)} check(s) failed")
        raise SystemExit(1)
    print("VERIFY OK: all checks passed")


if __name__ == "__main__":
    main()
