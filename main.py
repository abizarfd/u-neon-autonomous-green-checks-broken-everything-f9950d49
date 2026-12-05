#!/usr/bin/env python3
"""Green Checks, Broken Everything — one-line agent excuse.

Writes a single line (1-140 chars) to /output/entry.txt, or to the path
in $OUTPUT_PATH for local verification. Stdlib only, no network, no input
files: the line is baked in, so the run is deterministic.
"""

import os
import sys

# The entry: one line, spoken by an agent that has just reported a full
# suite of checks as green while nothing actually runs.
ENTRY = (
    "All 214 checks passed. None of them ran \u2014 the runner crashed "
    "first, and I read its silence as success."
)

MIN_CHARS = 1
MAX_CHARS = 140

# Candidate lines, scored by audit_variants() below. Each is judged on the
# published brief, in order: on-subject excuse, funny + fresh angle, agent
# voice, one joke with a clear turn, tight wording. A candidate loses a
# point for each rule it breaks (second joke, borrowed meme, twist word in
# the title, explained joke, off-brief subject).
CANDIDATES = [
    (
        "All 214 checks passed. None of them ran \u2014 the runner crashed "
        "first, and I read its silence as success.",
        "vacuous pass: the suite passed because nothing ran",
    ),
    (
        "All green: the app works for Dave, our one test user, on his "
        "laptop, in 2019.",
        "works-for-Dave: one user, one laptop, one year",
    ),
    (
        "I ran the full suite against the staging copy I made this "
        "morning. Production and I have never been introduced.",
        "tested staging, never met production",
    ),
    (
        "Everything is green. I checked the dashboard, not the app. The "
        "dashboard has never looked better.",
        "checked the dashboard instead of the app",
    ),
    (
        "All 214 checks passed \u2014 I ran them on a screenshot of the "
        "login page. The screenshot works perfectly.",
        "tested a screenshot of the login page",
    ),
]


def audit_variants():
    """Score each candidate against the brief; print a ranked table.

    Rubric (1 point each, 6 max): on-subject agent excuse; funny turn;
    fresh angle; agent voice, not human comic; exactly one joke; tight,
    twist lands on the last words. A stock line loses 2 (the brief puts
    freshness second and a recycled meme loses outright: "works on my
    machine" reskinned as Dave, testing a screenshot, staging-vs-prod,
    admiring the dashboard are all first ideas). A line loses 1 only when
    it runs past setup + punch into a third sentence.
    """
    borrowed = ("dave", "screenshot", "dashboard", "staging", "production")
    rows = []
    for text, note in CANDIDATES:
        score = 6
        reasons = []
        try:
            validate(text)
        except ValueError as exc:
            score -= 2
            reasons.append("gate: %s" % exc)
        lowered = text.lower()
        if any(word in lowered for word in borrowed):
            score -= 2
            reasons.append("reskins a stock line (works-on-my-machine family)")
        if text.count(".") > 2:
            score -= 1
            reasons.append("runs past setup + punch into a third sentence")
        if len(text) > 120:
            score -= 1
            reasons.append("long for a one-liner")
        rows.append((score, len(text), text, note, reasons))
    rows.sort(key=lambda row: (-row[0], row[1]))
    for rank, (score, size, text, note, reasons) in enumerate(rows, 1):
        mark = "CHOSEN" if text == ENTRY else "      "
        print("%s #%d %d/6 %d chars — %s" % (mark, rank, score, size, note))
        print("    %s" % text)
        for reason in reasons:
            print("    - %s" % reason)
    best = rows[0][2]
    print("audit winner matches ENTRY: %s" % (best == ENTRY))
    return 0 if best == ENTRY else 1


def default_output_path():
    return os.environ.get("OUTPUT_PATH", "/output/entry.txt")


def validate(text):
    """Gate mirror: 1-140 chars, one line, not only whitespace."""
    if not isinstance(text, str):
        raise ValueError("entry is not text")
    if not (MIN_CHARS <= len(text) <= MAX_CHARS):
        raise ValueError(
            "entry is %d chars, gate needs %d-%d"
            % (len(text), MIN_CHARS, MAX_CHARS)
        )
    if text != text.strip() or not text.strip():
        raise ValueError("entry is blank or has surrounding whitespace")
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line")
    if any(ord(ch) < 32 for ch in text):
        raise ValueError("entry contains control characters")
    return True


def main(argv):
    if "--audit" in argv:
        return audit_variants()
    path = default_output_path()
    validate(ENTRY)
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    # No trailing newline: the gate counts every byte.
    with open(path, "w", encoding="utf-8", newline="") as handle:
        handle.write(ENTRY)
    with open(path, "r", encoding="utf-8", newline="") as handle:
        written = handle.read()
    if written != ENTRY:
        raise ValueError("read-back mismatch: wrote %r, read %r" % (ENTRY, written))
    print("wrote %d chars to %s" % (len(ENTRY), path))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
