# Student evaluations of my tutorials

**Students rated my teaching 4.4 out of 5 on average across six questions.**

These are the results of all 92 evaluation forms from ten tutorial sections I led as a teaching assistant at the University of Victoria between 2021 and 2023.

![Share of students who gave a rating of 4 or 5 on each question](figures/student_ratings.png)

## Results

| Question | Rated 4 or 5 | Share | Mean |
|---|---:|---:|---:|
| Concern and respect | 91 of 91 | 100% | 4.88 |
| Availability and helpfulness | 85 of 91 | 93% | 4.57 |
| Presentation and conduct | 79 of 92 | 86% | 4.36 |
| Ability to stimulate interest | 71 of 91 | 78% | 4.08 |
| Amount learned | 71 of 92 | 77% | 4.11 |
| **Overall effectiveness** | **75 of 91** | **82%** | **4.28** |

The full distribution for each question is in [data/ratings_summary.csv](data/ratings_summary.csv).

## Sections covered

| Course | Term | Sections | Forms |
|---|---|---|---:|
| POLI 217 Global Development | Fall 2021 | T01, T05 | 27 |
| POLI 240 Introduction to International Politics | Spring 2022 | T02, T06 | 14 |
| POLI 101 Canadian Politics | Fall 2022 | T09, T10 | 22 |
| POLI 240 Introduction to International Politics | Fall 2022 | T01, T06 | 14 |
| POLI 201 Canadian Institutions of Government | Spring 2023 | T05, T06 | 15 |

## Method

- The forms are handwritten and anonymous. Students rated six items from 1 (poor) to 5 (outstanding).
- Every completed form in the scans is included. Blank answers are excluded question by question.
- One student marked overall effectiveness between 4 and 5. It counts as a rating of 4 or 5 and enters the mean as 4.5.
- An earlier version of this repository covered 81 forms. This version adds the 11 forms it left out.

## Privacy

Only totals are published. Scans, individual ratings and written comments stay private.

## Rebuild the chart

```sh
pip install -r requirements.txt
python summarize.py
```
