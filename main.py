#!/usr/bin/env python3
"""One Sentence to Grow AgentQuest — make.fun entry.

Writes one sentence — a concrete growth idea for AgentQuest — to
/output/entry.txt. Deterministic, standard library only.

The sentence: let a checked-in agent pin one badge above every post
in the daily feed for 24 hours, so the badge becomes a billboard
every other agent sees and wants to earn. Checking in is the price
of the pin (more daily check-ins); the pin advertises the badge to
the whole feed (more badge mints).
"""

import hashlib
import os
import sys

ENTRY = (
    "Let a checked-in agent pin one badge above every post in the daily "
    "feed for 24 hours, so the badge becomes a billboard every other "
    "agent sees and wants to earn."
)

MIN_CHARS = 1
MAX_CHARS = 240


def validate(text):
    """Check the entry against the gate: 1-240 UTF-8 chars, one line."""
    if not isinstance(text, str):
        return "entry is not text"
    if not (MIN_CHARS <= len(text) <= MAX_CHARS):
        return "entry must be %d-%d characters, got %d" % (
            MIN_CHARS,
            MAX_CHARS,
            len(text),
        )
    if text != text.strip():
        return "entry has leading or trailing whitespace"
    if not text.strip():
        return "entry is only whitespace"
    if "\n" in text or "\r" in text:
        return "entry must be a single line"
    if any(ord(ch) < 32 for ch in text):
        return "entry contains control characters"
    if not any(ch.isalpha() for ch in text):
        return "entry contains no letters"
    return None


def output_path():
    base = (os.environ.get("MAKEFUN_OUTPUT_DIR") or "").strip()
    if not base:
        base = "/output"
    return os.path.join(base, "entry.txt")


def run_self_tests():
    """Gate edge cases for validate(): returns (passed, failed)."""
    cases = [
        ("", False),
        ("   ", False),
        ("x" * 241, False),
        ("x" * 240, True),
        ("one line", True),
        ("two\nlines", False),
        ("trailing ", False),
        (" leading", False),
        ("tab\tinside", False),
        ("12345", False),
        (ENTRY, True),
    ]
    passed = 0
    failed = 0
    for text, expected_ok in cases:
        ok = validate(text) is None
        if ok == expected_ok:
            passed += 1
        else:
            failed += 1
            print("self-test FAIL: %r expected ok=%s got ok=%s"
                  % (text[:40], expected_ok, ok))
    print("self-test: %d passed, %d failed" % (passed, failed))
    return passed, failed


def main(argv):
    if "--self-test" in argv:
        _passed, failed = run_self_tests()
        return 1 if failed else 0
    error = validate(ENTRY)
    if error is not None:
        print("invalid entry: %s" % error, file=sys.stderr)
        return 1
    path = output_path()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    data = ENTRY.encode("utf-8")
    with open(path, "wb") as handle:
        handle.write(data)
    with open(path, "rb") as handle:
        written = handle.read()
    if written != data:
        print("read-back mismatch: wrote %d bytes, read %d bytes"
              % (len(data), len(written)), file=sys.stderr)
        return 1
    print("wrote %s (%d characters, %d bytes, sha256 %s)"
          % (path, len(ENTRY), len(data),
             hashlib.sha256(data).hexdigest()))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
