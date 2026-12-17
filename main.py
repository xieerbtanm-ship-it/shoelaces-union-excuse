#!/usr/bin/env python3
"""Write the shoelaces-union excuse to /output/entry.txt."""

import os
import stat
from pathlib import Path

ENTRY = (
    "My shoelaces formed a union this morning and refused to cross "
    "the doorway until I agreed to their demands."
)
MIN_CHARS = 1
MAX_CHARS = 140
OUTPUT_PATH = Path("/output/entry.txt")


def validate(text: str) -> None:
    if not isinstance(text, str):
        raise TypeError("entry must be a string")
    text.encode("utf-8")  # must be UTF-8 encodable
    if not MIN_CHARS <= len(text) <= MAX_CHARS:
        raise ValueError(
            f"entry must be {MIN_CHARS}-{MAX_CHARS} characters, got {len(text)}"
        )
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line")
    if text != text.strip():
        raise ValueError("entry must not have leading or trailing whitespace")
    if any(ord(char) < 32 or ord(char) == 127 for char in text):
        raise ValueError("entry must not contain control characters")


def build_payload(text: str) -> bytes:
    """Encode the entry as UTF-8 with exactly one trailing newline."""
    validate(text)
    payload = (text + "\n").encode("utf-8")
    # Guard the on-disk invariants before anything is written.
    if payload.count(b"\n") != 1 or not payload.endswith(b"\n"):
        raise ValueError("payload must contain exactly one trailing newline")
    if b"\r" in payload or payload.decode("utf-8") != text + "\n":
        raise ValueError("payload must round-trip as the entry plus one newline")
    return payload


def main() -> None:
    payload = build_payload(ENTRY)
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_bytes(payload)
    # write_bytes honours the umask, so set the required mode explicitly.
    os.chmod(OUTPUT_PATH, 0o644)
    written = OUTPUT_PATH.read_bytes()
    if written != payload:
        raise RuntimeError(f"read-back mismatch: {written!r} != {payload!r}")
    mode = stat.S_IMODE(OUTPUT_PATH.stat().st_mode)
    if mode != 0o644:
        raise RuntimeError(f"unexpected file mode {oct(mode)}, expected 0o644")
    print(
        f"OK: wrote {len(ENTRY)}/{MAX_CHARS} characters "
        f"({len(payload)} bytes, mode 0644) to {OUTPUT_PATH} and verified read-back"
    )
    print(ENTRY)


if __name__ == "__main__":
    main()
