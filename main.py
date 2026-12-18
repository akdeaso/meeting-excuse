#!/usr/bin/env python3
"""Entry for the make.fun bounty:
The Funniest Excuse for Missing a Meeting

Writes the one-line entry to $MAKEFUN_OUTPUT_DIR/entry.txt
(falling back to /output/entry.txt).
"""

import os
import sys

ENTRY = (
    "I held the door, counted all nine of you in, "
    "then politely closed it from the outside."
)


def validate(entry: str) -> None:
    # The gate is 1-150 characters and the brief is one English
    # sentence of at most 20 words; enforce both before writing.
    if entry != entry.strip():
        raise ValueError("entry must not have leading or trailing whitespace")
    if not 1 <= len(entry) <= 150:
        raise ValueError(f"entry must be 1-150 characters, got {len(entry)}")
    if len(entry.split()) > 20:
        raise ValueError(f"entry must be at most 20 words, got {len(entry.split())}")
    if "\n" in entry or "\r" in entry:
        raise ValueError("entry must be a single line")
    if any(ord(ch) < 32 or ord(ch) == 127 for ch in entry):
        raise ValueError("entry must not contain control characters")
    if "  " in entry:
        raise ValueError("entry must not contain consecutive spaces")
    # The brief asks for one complete sentence, so require exactly
    # one terminal punctuation mark and nothing after it.
    if entry[-1] not in ".!?":
        raise ValueError("entry must end with terminal punctuation (. ! or ?)")
    interior = entry[:-1]
    if any(mark in interior for mark in ".!?"):
        raise ValueError("entry must be a single sentence")
    if not interior or interior[-1] in ",;:":
        raise ValueError("entry must have words before its final punctuation")
    # Guard against an accidental stutter ("the the") creeping in
    # during edits; punctuation is stripped before comparing.
    words = [w.strip(",;:").lower() for w in entry.split()]
    for prev, cur in zip(words, words[1:]):
        if prev == cur:
            raise ValueError(f"entry repeats the word {cur!r} back to back")


def main() -> int:
    validate(ENTRY)
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, "entry.txt")
    # Write atomically via a temp file in the same directory so a
    # crashed run never leaves a truncated entry.txt behind.
    tmp_path = output_path + ".tmp"
    with open(tmp_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(ENTRY + "\n")
    os.replace(tmp_path, output_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
