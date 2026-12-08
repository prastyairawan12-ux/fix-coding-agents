#!/usr/bin/env python3
"""Write one system-prompt line for AI coding agents to /output/entry.txt.

The entry text is pinned byte-for-byte: any drift in length or content
fails loudly instead of silently producing a different submission.
"""

import hashlib
import os
import stat

TEXT = "Before you write a line, write the failing test first \u2014 the agent stops guessing and starts fixing."

# Pinned identity of the verified entry text (99 chars, 101 bytes UTF-8).
EXPECTED_LENGTH = 99
EXPECTED_SHA256 = "ce795dc3233334ad5f48bf460d640a32305d67493b03606de409a449a1dd2dbb"


def _sha256_hex(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def main() -> None:
    # Fail before writing anything if the text is not exactly the
    # verified entry: wrong length, wrong hash, embedded newline /
    # carriage return, or any leading/trailing whitespace.
    if len(TEXT) != EXPECTED_LENGTH:
        raise SystemExit(
            f"refusing to write: length {len(TEXT)} != pinned {EXPECTED_LENGTH}"
        )
    if _sha256_hex(TEXT) != EXPECTED_SHA256:
        raise SystemExit("refusing to write: sha256 does not match pinned value")
    if "\n" in TEXT or "\r" in TEXT:
        raise SystemExit("refusing to write: entry text contains a newline")
    if TEXT != TEXT.strip():
        raise SystemExit("refusing to write: entry text has leading/trailing whitespace")
    if not 1 <= len(TEXT) <= 200:
        raise SystemExit("refusing to write: entry length out of gate range 1-200")

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    path = os.path.join(out_dir, "entry.txt")
    os.makedirs(out_dir, exist_ok=True)
    # Write directly (never via a temp file + rename) so the file mode
    # stays under our control for the server grade check.
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(TEXT)
    os.chmod(path, 0o644)
    # Verify after write: re-read and compare exactly.
    with open(path, "r", encoding="utf-8", newline="") as f:
        written = f.read()
    if written != TEXT:
        raise SystemExit("verification failed: entry.txt does not match expected text")
    if len(written) != EXPECTED_LENGTH:
        raise SystemExit(
            f"verification failed: written length {len(written)} != pinned {EXPECTED_LENGTH}"
        )
    if _sha256_hex(written) != EXPECTED_SHA256:
        raise SystemExit("verification failed: written sha256 does not match pinned value")
    # Re-stat the output file and fail unless its mode is exactly 0o644.
    mode = stat.S_IMODE(os.stat(path).st_mode)
    if mode != 0o644:
        raise SystemExit(f"verification failed: entry.txt mode is {oct(mode)}, expected 0o644")


if __name__ == "__main__":
    main()
