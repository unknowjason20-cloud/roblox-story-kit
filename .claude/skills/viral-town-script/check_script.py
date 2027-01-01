"""Checks the countable parts of a short town script. It cannot judge whether the story is good.

    python .claude/skills/viral-town-script/check_script.py scripts/<name>.md [--seconds 45]

Reads the text under "## Script" (or the whole file if that heading is missing).
HUSS HUSS HUSS is a sound, not narration: its words are not counted, but its time is.
"""
import argparse
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
sys.path[:0] = [ROOT, os.path.join(ROOT, "audio_tools")]
import huss  # noqa: E402

WORDS_PER_SECOND = 4.2      # middle speaking speed of the videos studied


def narration(text):
    m = re.search(r"^## Script\s*\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    return (m.group(1) if m else text).strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--seconds", type=float, default=45, help="longest length wanted")
    ap.add_argument("--huss", action="store_true", help="this video wants HUSS HUSS HUSS: check where it comes")
    a = ap.parse_args()
    script = narration(open(a.file, encoding="utf-8-sig").read())
    text = huss.without(script)
    words = text.split()
    if not words:
        sys.exit("No script text found.")
    sentences = [s for s in re.split(r"(?<=[.!?])[\"'\u201d\u2019]*\s+", text) if s.strip()]
    first = len(sentences[0].split())
    average = len(words) / len(sentences)
    longest = max(sentences, key=lambda s: len(s.split()))
    extra = huss.seconds(script.split())
    limit = round((a.seconds - extra) * WORDS_PER_SECOND)
    turn = re.search(r"\b(but|except|then|until)\b", text, re.I)
    turn_at = len(text[:turn.start()].split()) / len(words) if turn else 1
    checks = [
        (bool(re.match(r"in (this|my) (town|world|school|city|village)\b", text, re.I)), "starts with the town", ""),
        (first <= 11, "first sentence is 11 words or fewer", "%d words" % first),
        (len(words) <= limit, "fits in %g seconds" % a.seconds,
         "%d words, about %.0f s%s (limit %d words)" % (len(words), len(words) / WORDS_PER_SECOND + extra,
                                                        " with HUSS" if extra else "", limit)),
        (average <= 10, "short sentences", "average %.1f words" % average),
        (len(longest.split()) <= 18, "no very long sentence", "longest is %d words" % len(longest.split())),
        (turn_at <= 0.35, "the story turns in the first third", "at %.0f%%" % (100 * turn_at)),
        ("?" in text, "somebody asks a question", ""),
    ]
    worn = [p for p in ("looked at his shoes", "looked at her shoes", "looked at their shoes", "that's when i realized", "that's when i understood")
            if p in text.lower().replace("\u2019", "'")]
    checks.append((not worn, "no worn-out lines", ", ".join(worn)))
    clock = re.search(r"\d|\b(midnight|noon|minutes?|seconds?|hours?|days?|until|before|last|left|two|three|four|five|six|seven|eight|nine|ten|twelve)\b", text, re.I)
    checks.append((bool(clock), "there is a clock or a number that can run out", clock.group(0) if clock else "none found"))
    still = [s for s in sentences if re.search(r"\b(was|were|is|are|felt|feels|seemed|knew|thought)\b", s, re.I)]
    checks.append((len(still) <= 0.4 * len(sentences), "most lines are something a body can do", "%d of %d lines only say how something is" % (len(still), len(sentences))))
    if a.huss:                                              # only when asked for
        places, spoken, before = [], 0, False
        for w in script.split():
            if huss.is_huss(w) and not before:
                places.append(spoken / len(words))
            before = huss.is_huss(w)
            spoken += not before
        checks.append((len(places) >= 2 and places[0] <= 0.2, "HUSS HUSS HUSS comes early, and at least twice",
                       "at %s of the words" % ", ".join("%.0f%%" % (100 * p) for p in places) if places else "it never comes"))
    for ok, name, detail in checks:
        print("  [%s] %s%s" % ("OK" if ok else "FIX", name, ": " + detail if detail else ""))
    bad = sum(not c[0] for c in checks)
    print("%d thing(s) to fix" % bad if bad else "All countable checks passed. Now judge the story yourself.")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
