#!/usr/bin/env python3
"""One-Line Office Joke Laugh-Off — make.fun entry.

Writes one original one-line joke about office life to
/output/entry.txt: UTF-8 text, 1-200 characters, one line, no
trailing newline.

The judge reads entries two at a time on its published brief, most
important first:

  1. It is a one-line joke about office life, with a meeting, a
     manager, a deadline, a cubicle or a commute at its centre.
  2. It earns a real laugh on first read, the kind a colleague
     would repeat by the coffee machine.
  3. It turns on a fresh twist a practised reader of office jokes
     has not met before, not a recycled printer, meeting or Monday
     punchline.
  4. It is built as one tight line where every word works, with no
     throat-clearing setup and no punchline explained afterwards.
  5. It speaks to anyone who has sat in an open-plan office this
     year, so the situation lands without being spelled out.

The program scores a shortlist of candidate lines against those
criteria (weights follow the judge's priority order) and writes the
winner. Deterministic: no network, no input, no randomness.
"""

import os
import sys

# Criterion weights, in the judge's priority order (criterion 1 is a
# pass/fail gate applied before scoring; 2 matters most, then 3, 4, 5).
WEIGHTS = {
    "laugh": 4,       # criterion 2
    "fresh": 3,       # criterion 3
    "tight": 2,       # criterion 4
    "universal": 1,   # criterion 5
}

# Revision 1 — crowded-angle penalty. The field is full of the same
# retreads ("this meeting could have been an email", "per my last
# email", reply-all, Monday dread), so a line built on one of those
# families caps how fresh it can feel no matter how well it is
# written. A line on a crowded angle takes a flat penalty, so a fresh
# idea is not beaten by a polished retread. The penalty is small
# (3 of 100): it only separates near-ties and never overturns a
# clear lead. None of the candidates below triggers it; it is here
# so the rule is enforced, not assumed.
# Revision 3 — tightened the deadline candidate: the old tail
# ("interesting, but not to be trusted") explained the punchline
# instead of letting it land, which criterion 4 forbids, so the
# line now ends on the comparison itself. Its tight score rises
# accordingly.
CROWDED_ANGLE_PENALTY = 3
CROWDED_ANGLES = (
    "could have been an email",
    "per my last email",
    "reply all",
    "monday",
)

# Each criterion scored 0-10. Scores are the author's honest read of
# the line against the judge's brief, fixed before the winner is
# picked; the code only adds them up.
CANDIDATES = [
    (
        "Our open-plan office has no walls, so I know my deskmate's "
        "divorce details but not his surname.",
        10, 9, 9, 8,
    ),
    (
        "My manager asked for a quick word and used four thousand "
        "of them.",
        9, 8, 10, 9,
    ),
    (
        "We held a meeting to decide if we needed a meeting, and it "
        "voted yes.",
        9, 8, 10, 8,
    ),
    (
        "The commute is the only part of my day with no meetings, "
        "which is why I take the slow train.",
        8, 9, 8, 7,
    ),
    (
        "My train is late so often that my manager now greets me "
        "with 'morning' at lunchtime.",
        8, 8, 9, 8,
    ),
    (
        "The deadline moved three times, so I now treat it like a "
        "weather forecast.",
        8, 8, 9, 8,
    ),
    (
        "My manager says 'we' when the work is done and 'you' when "
        "it isn't.",
        8, 6, 10, 9,
    ),
    (
        "The meeting ended with 'let's take this offline', which is "
        "office for 'let's never speak of this again'.",
        8, 6, 8, 9,
    ),
    (
        "My manager calls it 'constructive feedback' when he repeats "
        "my idea back to me in a louder voice.",
        9, 8, 8, 8,
    ),
    (
        "The agenda said 'quick sync' and the calendar said two "
        "hours, and somehow both were lying.",
        8, 7, 9, 8,
    ),
    (
        "I missed my train, caught the next one, and still arrived "
        "before the manager who lives ten minutes away.",
        8, 8, 8, 7,
    ),
    (
        "The lift knows more about my colleagues than I do: three "
        "break-ups and one resignation between floors.",
        8, 9, 7, 6,
    ),
]


def score(candidate):
    """Weighted total out of 100, following the judge's priority order,
    minus the crowded-angle penalty where one applies."""
    text, laugh, fresh, tight, universal = candidate
    total = (
        WEIGHTS["laugh"] * laugh
        + WEIGHTS["fresh"] * fresh
        + WEIGHTS["tight"] * tight
        + WEIGHTS["universal"] * universal
    )
    lowered = text.lower()
    if any(angle in lowered for angle in CROWDED_ANGLES):
        total -= CROWDED_ANGLE_PENALTY
    return total


def is_single_sentence(text):
    """Criterion 1 gate: one sentence, one line, no second thought."""
    stripped = text.strip()
    if not stripped or "\n" in stripped:
        return False
    # Exactly one sentence terminator, at the very end.
    terminators = sum(stripped.count(c) for c in ".!?")
    return terminators == 1 and stripped[-1] == "."


def pick_winner():
    """Highest score wins; ties break to the shorter text, then
    alphabetically — deterministic, and shorter matches the contest's
    own tie-break (smaller text places first)."""
    scored = []
    for candidate in CANDIDATES:
        text = candidate[0]
        if not is_single_sentence(text):
            continue
        if not 1 <= len(text) <= 200:
            continue
        scored.append((score(candidate), len(text), text))
    if not scored:
        raise SystemExit("no candidate passes the gate")
    scored.sort(key=lambda item: (-item[0], item[1], item[2]))
    return scored


def main():
    ranked = pick_winner()
    winner_score, winner_len, winner = ranked[0]
    print("ranked candidates (score / chars):")
    for entry_score, entry_len, entry_text in ranked:
        print(f"  {entry_score:3d} / {entry_len:3d}  {entry_text}")
    print(f"winner: {winner_score}/100, {winner_len} chars")

    out_dir = os.environ.get("MAKEFUN_OUTPUT", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.txt")
    with open(out_path, "w", encoding="utf-8", newline="") as handle:
        handle.write(winner)
    os.chmod(out_path, 0o644)

    # Gate self-check: UTF-8, 1-200 chars, one line, not blank,
    # no trailing newline.
    raw = open(out_path, "rb").read()
    text = raw.decode("utf-8")
    assert 1 <= len(text) <= 200, "length outside 1-200"
    assert text == text.strip(), "leading/trailing whitespace"
    assert "\n" not in text, "must be a single line"
    assert is_single_sentence(text), "must be a single sentence"
    assert not raw.endswith(b"\n"), "no trailing newline"
    print(f"wrote {out_path} ({len(text)} chars, gate OK)")


if __name__ == "__main__":
    sys.exit(main())
