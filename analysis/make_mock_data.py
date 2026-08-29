"""Generate SYNTHETIC demonstration data so anyone can run the pipeline publicly.

This data is invented (fixed random seed) and contains no real student record.
It exists only to prove the pipeline runs end-to-end; the real evidence lives in
data/aggregates/, produced locally from private data.
"""
import csv
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
random.seed(20260829)

COURSES = ["DEMO1", "DEMO2", "DEMO3", "DEMO4"]
TERMS = ["Term A", "Term B", "Term C", "Term D"]

# synthetic comment fragments built from neutral, theme-bearing phrases
FRAGMENTS = [
    "clear explanations of difficult concepts",
    "always prepared with slides and a plan",
    "facilitated group discussion and encouraged participation",
    "helpful and available to answer questions outside class",
    "gave useful feedback on the assignment and paper",
    "created a respectful and comfortable environment",
    "organized presentations that were easy to understand",
    "supportive and kind toward every student",
]


def gen_rating():
    # high-skewed 1..5, occasional blank
    r = random.random()
    if r < 0.55:
        return 5
    if r < 0.85:
        return 4
    if r < 0.95:
        return 3
    if r < 0.98:
        return 2
    return ""  # blank


def main():
    ratings_p = os.path.join(ROOT, "data", "mock_ratings.csv")
    comments_p = os.path.join(ROOT, "data", "mock_comments.csv")
    os.makedirs(os.path.dirname(ratings_p), exist_ok=True)

    with open(ratings_p, "w", newline="", encoding="utf-8") as fr, \
         open(comments_p, "w", newline="", encoding="utf-8") as fc:
        wr = csv.writer(fr)
        wc = csv.writer(fc)
        wr.writerow(["course", "tutorial", "term", "resp_id",
                     "q1", "q2", "q3", "q4", "q5", "q6",
                     "source_pdf", "source_page", "has_unclear"])
        wc.writerow(["resp_id", "course", "tutorial", "term", "source_page", "comment"])
        n = 0
        for ci, course in enumerate(COURSES):
            term = TERMS[ci]
            for tut in ["T01", "T02"]:
                for page in range(1, random.randint(8, 12)):
                    n += 1
                    rid = f"{course}-{tut}-R{page:02d}"
                    qs = [gen_rating() for _ in range(6)]
                    wr.writerow([course, tut, term, rid, *qs,
                                 "SYNTHETIC-demo", page, "mock"])
                    k = random.randint(1, 3)
                    text = "; ".join(random.sample(FRAGMENTS, k))
                    wc.writerow([rid, course, tut, term, page, text])
    print(f"wrote {n} synthetic respondents -> {ratings_p} + {comments_p}")


if __name__ == "__main__":
    main()
