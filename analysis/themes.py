"""Transparent, human-readable keyword dictionary for written-feedback comments.

This is a REPRODUCIBLE FIRST PASS: each comment is matched to zero or more THEMES
by simple, inspectable keyword matching (case-insensitive, word-ish boundaries).
No machine-learning, no black box. The pipeline writes its output to
`theme_topics_keyword.csv` (in `data/aggregates/` for the real comments, in
`data/aggregates_demo/` for the synthetic data).

It identifies TOPICS only, not sentiment, so its counts differ from the published
figures. The published theme counts (`data/aggregates/theme_valence_counts.csv`)
come from a separate MANUAL reading in which each theme a comment raises was tagged
strength / suggestion / mixed; see DATA.md. Only aggregate counts are ever published
-- never the comment text (BC FIPPA / UVic GV0235: verbatim comments are personal
information).

A single comment may match several themes, so theme counts do not sum to the
number of comments.
"""
import re

# theme -> list of keyword stems (matched as whole-word-ish, case-insensitive)
THEMES = {
    "Clear explanations": [
        "explain", "explanation", "explaining", "explan", "clear", "clearly",
        "understand", "understood", "understanding", "concept", "concepts",
        "break down", "breaks down", "straightforward", "straight forward",
        "easy to understand", "informative", "insightful",
    ],
    "Helpful & available": [
        "helpful", "helped", "help", "available", "availability", "outside",
        "contact", "reply", "replied", "respond", "answer", "answers",
        "willing", "willingness", "accessible", "accommodating",
    ],
    "Respectful & supportive": [
        "respect", "respectful", "comfortable", "safe", "kind", "welcom",
        "inclusiv", "inclusivity", "encourage", "encouraged", "encouraging",
        "support", "supportive", "care", "cares", "cared", "considerate",
        "compassion", "patient", "genuine", "thoughtful",
    ],
    "Discussion facilitation": [
        "discuss", "discussion", "discussions", "participat", "engage",
        "engaging", "engaged", "facilitate", "facilitates", "facilitating",
        "group", "groups", "share", "sharing", "conversation", "conversations",
        "peer", "peers", "participation",
    ],
    "Preparation & organization": [
        "prepared", "preparation", "preperation", "organize", "organized",
        "organ", "slides", "powerpoint", "powerpoints", "presentation",
        "presentations", "plan", "planned",
    ],
    "Useful feedback": [
        "feedback", "assignment", "assignments", "marking", "marks", "paper",
        "papers", "exam", "midterm", "final", "review", "reviewed", "grade",
        "grading", "term paper",
    ],
}


def _matches(text, stem):
    """Whole-word-ish, case-insensitive containment for a keyword stem."""
    return re.search(r"(?<![a-z])" + re.escape(stem.lower()), text.lower()) is not None


def code_comment(text):
    """Return the sorted set of themes a comment matches."""
    if not text or not text.strip():
        return set()
    return {theme for theme, stems in THEMES.items()
            if any(_matches(text, s) for s in stems)}


def theme_order():
    return list(THEMES.keys())
