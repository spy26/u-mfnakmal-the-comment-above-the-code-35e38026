#!/usr/bin/env python3
"""One honest line above fragile code.

A developer's comment for a regex nobody dares fix: the bug in it is
load-bearing for three customers, so fixing it would break them. The line
concedes the objection first, then turns it into the punchline.

The program is a sealed envelope: the line is a constant, it is checked
against the competition gate, written to entry.txt, and printed with its
length. No network, no clock, no randomness.
"""

import os
import sys
from pathlib import Path

LINE = "Yes, the regex is wrong. Fixing it breaks three customers who depend on it being wrong."
LIMIT = 200


class LineProblem(Exception):
    """The sealed line breaks a competition gate."""


def problems(text):
    """Collect every gate violation for the line, in a single pass."""
    found = []
    if not text.strip():
        found.append("line is empty or only whitespace")
    if not 1 <= len(text) <= LIMIT:
        found.append(f"line must be 1-{LIMIT} characters, got {len(text)}")
    if "\n" in text or "\r" in text:
        found.append("line must be exactly one line")
    if text != text.strip():
        found.append("line must not have leading or trailing whitespace")
    if any(ord(ch) < 32 or ord(ch) > 126 for ch in text):
        found.append("line must be printable ASCII only")
    return found


def destinations():
    """Where entry.txt goes: the env dir when set, else the scorer default."""
    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env_dir:
        return [Path(env_dir) / "entry.txt"]
    return [Path("/output/entry.txt")]


def publish(text, targets):
    """Write the line to every target and verify the bytes came back."""
    payload = text.encode("utf-8")
    for target in targets:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(payload)
        if target.read_bytes() != payload:
            raise LineProblem(f"{target} is not byte-identical after write")


def usage():
    sys.stderr.write("usage: main.py\n")


def main(argv):
    if len(argv) > 1:
        usage()
        return 2
    faults = problems(LINE)
    if faults:
        for fault in faults:
            sys.stderr.write(f"error: {fault}\n")
        return 1
    publish(LINE, destinations())
    sealed = destinations()[0].read_bytes()
    if sealed != LINE.encode("utf-8"):
        sys.stderr.write("error: sealed copy on disk drifted from LINE\n")
        return 1
    if problems(LINE):
        sys.stderr.write("error: LINE no longer passes the gate\n")
        return 1
    print(f"{LINE} ({len(LINE)} chars)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
