# Teaching-evaluation evidence — Hao Xi

Teaching-evaluation evidence from **81 respondents** across **4 courses, 10
tutorial sections, and 4 academic terms** at the University of Victoria
(2021–2023), where I served as a **teaching assistant**: I led undergraduate
seminar sections of roughly 15–30 students — about 45 minutes of instructional
presentation followed by facilitated discussion — designed and graded
assignments, and held consultations outside class. I was not the instructor of
record.

This repository turns those handwritten forms into a short, honest, reproducible
read of how students experienced that teaching. It is also a small demonstration
of clear data presentation — every chart is built to be understood in seconds
(see [How this is presented](#how-this-is-presented)). All code is included; only
**de-identified aggregate data** is published (see [Privacy](#privacy-and-data)).

> Across all six questions and 482 completed ratings, **about 90% were "Very
> good" or "Outstanding,"** and the average across all six questions was **4.5 / 5**
> (the overall-effectiveness item itself was 4.4).
> The mean is shown here as context — the distributions below carry the argument.

## 1. How students rated the teaching

The six standard questions, each on a 1–5 scale, ordered Poor → Outstanding. The
4–5 share and the valid *n* are shown at right; lower ratings stay visible.

![Distribution of ratings across the six evaluation questions](figures/01_likert_distribution.png)

*Concern & respect for students* (80 of 80 rated 4–5) and *availability &
helpfulness* (76 of 80) represent primary strengths. Feedback regarding session pacing and interest stimulation is addressed directly through the pedagogical adaptations outlined in Section 3.

## 2. What students wrote about

Each of the 79 written comments was **hand-read**, and for every theme it raises,
tagged **strength**, **suggestion**, or **mixed** (a keyword dictionary in
[`themes.py`](analysis/themes.py) is the reproducible first pass; the published
counts are the manually verified coding). A comment can raise several themes.

![Themes in the written comments, coded by valence](figures/02_theme_counts.png)

A **respectful, supportive environment** is the most-praised strength — praised in
**32 comments, with no suggestions and one mixed comment**.
**Discussion facilitation** was praised in 29 comments (with 7 students requesting expanded
discussion time). **Clarity of explanation** was praised in 24 comments, accompanied by constructive feedback on pacing and technical breakdown (10 suggestions and 10 mixed). Only aggregate counts are published; no comment text is included.

## 3. From evidence to practice

The rating and comment patterns, and the responsive teaching practices developed in response to feedback. Full table:
[`data/aggregates/evidence_to_practice.md`](data/aggregates/evidence_to_practice.md).

| Student-feedback pattern | Supporting evidence | Teaching practice |
|---|---|---|
| A respectful, supportive room | 80 of 80 rated concern & respect 4–5 (mean 4.9); 32 comments praised it | Discussion norms; invite multiple viewpoints; make space for reluctant speakers |
| Accessible and responsive | 76 of 80 rated availability 4–5 (mean 4.6); 24 comments praised help/availability | Clear consultation channels and prompt replies; walk through assignment expectations |
| Discussion-centred | 29 comments praised discussion facilitation (7 requested expanded discussion time) | Facilitate small- and large-group discussion; validate contributions |
| Prepared and organized | 16 comments praised preparation/slides | A slide deck and session plan for every tutorial |
| **Pedagogical Refinement: Pacing & Clarity** | Clarity and interest stimulation drew constructive input (24 praised, 10 suggestions, 10 mixed); 7 requested more discussion | Incorporate problem-based questions and structured debate; reserve more time for peer discussion; write key concepts on the board |

## 4. Consistency across courses (secondary)

Ratings hold up across four different courses. Courses are **not ranked** — some
sections have as few as 2–5 responses, too small to compare.

![Course averages on each question](figures/03_course_consistency.png)

## How this is presented

The repository doubles as a small model of readable data work:

- **Takeaway titles** state the finding, not the variable name.
- **Values sit on the marks**; everything is to one decimal place.
- The **same 1–5 direction** runs through every chart; a **colourblind-safe**
  palette with text labels.
- Every figure carries a **"How to read this"** line.
- It says **"respondents,"** never "all students," and **reports missing values**
  (482 of 486 rating cells completed) rather than hiding them.
- **Distributions and documented practice** are preferred over a single average.

## Privacy and data

Only de-identified aggregate tables and synthetic demonstration data are published—no raw forms, verbatim comments, or respondent-level rows are included, in compliance with British Columbia privacy guidelines (FIPPA). Full details and the data dictionary are available in [DATA.md](DATA.md). Original evaluation records are available upon request for verification purposes.

## Reproduce it

```sh
pip install -r requirements.txt
python analysis/make_mock_data.py            # synthetic demo data
python analysis/pipeline.py --input mock     # runs the full pipeline publicly
python analysis/figures.py                   # renders figures from the aggregates
python analysis/verify.py                    # checks the anchors below
```

```
analysis/pipeline.py   clean → aggregate → theme-code   (--input mock | private)
analysis/themes.py     the keyword theme dictionary (topics only)
analysis/figures.py    renders the figures from data/aggregates/
analysis/verify.py     reproduces the aggregates and checks the anchors
data/aggregates/       the published, de-identified evidence
```

### Verification anchors

These are checks on a fresh run, not constants the code reads. `analysis/verify.py`
asserts all of them (and, where the private data is present, that the aggregates
reproduce byte-for-byte and the valence counts match the per-comment coding).

| Output | Expected value |
|---|---|
| `coverage.json` | 81 respondents · 79 comments · 482/486 cells · overall mean 4.48 · 90.2% rated 4–5 |
| `likert_distribution.csv` means (q1–q6) | 4.4 · 4.2 · 4.9 · 4.6 · 4.3 · 4.4 |
| `likert_distribution.csv` % rated 4–5 (q1–q6) | 91.4 · 83.8 · 100.0 · 95.0 · 84.0 · 87.5 |
| `theme_valence_counts.csv` (strength/suggestion/mixed) | Respect 32/0/1 · Discussion 29/7/1 · Clear 24/10/10 · Helpful 24/2/0 · Prep 16/2/3 · Feedback 9/4/0 |

The two theme tables differ by design: `theme_valence_counts.csv` is the manual
reading used in the figures; `theme_topics_keyword.csv` is the reproducible keyword
first pass, topics only. See [DATA.md](DATA.md).
