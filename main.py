#!/usr/bin/env python3
"""Write the smart fridge's 2 AM group-chat message to /output/entry.txt.

Exactly one short sentence: what the fridge tells the family group chat
after its door is opened for the fourth time at 2 AM. Standard library
only.
"""

import os

# Sharpened from the first draft (154 chars): "your fourth visit" pins
# the blame on one person for the group chat, and dropping "already"
# lands the punchline faster. 147 chars, well inside the 180 cap.
LINE = (
    "Family group chat, 2 AM: That's your fourth visit tonight—either "
    "commit to the leftover noodles or admit you're just here to check "
    "if I missed you."
)

OUTPUT_DIR = "/output"
OUTPUT_NAME = "entry.txt"
MAX_CHARS = 180


def validate(line: str) -> str:
    """Guard the brief's contract: exactly one sentence, 1-180 characters.

    Beyond the length cap, reject anything that would read as more (or
    less) than one clean sentence in the group chat: embedded newlines,
    control characters, padding, doubled spaces, or a second sentence
    terminator hiding mid-line.
    """
    if "\n" in line or "\r" in line:
        raise ValueError("entry must be a single line")
    if not line.strip():
        raise ValueError("entry must not be blank")
    if line != line.strip():
        raise ValueError("entry must not have leading/trailing whitespace")
    if "  " in line:
        raise ValueError("entry must not contain doubled spaces")
    if any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in line):
        raise ValueError("entry must not contain control characters")
    if line[-1] not in ".!?":
        raise ValueError("entry must end with sentence punctuation")
    if any(ch in ".!?" for ch in line[:-1]):
        raise ValueError("entry must be exactly one sentence")
    if not 1 <= len(line) <= MAX_CHARS:
        raise ValueError(f"entry must be 1-{MAX_CHARS} chars, got {len(line)}")
    line.encode("utf-8")  # raises if not encodable as UTF-8
    return line


def _write_to(output_dir: str) -> str:
    """Create output_dir and write entry.txt there, mode exactly 0644.

    Uses os.open with an explicit 0o644 mode (never a temp file plus
    rename, which can carry restrictive permissions), then chmods so a
    pre-existing file with a tighter mode is repaired too.
    """
    os.makedirs(output_dir, exist_ok=True)
    path = os.path.join(output_dir, OUTPUT_NAME)
    if os.path.exists(path):
        try:
            os.chmod(path, 0o644)
        except OSError:
            pass
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
    try:
        data = (validate(LINE) + "\n").encode("utf-8")
        while data:  # os.write may accept only part of the buffer
            written = os.write(fd, data)
            if written <= 0:
                raise OSError("short write to entry file")
            data = data[written:]
        os.fsync(fd)
    finally:
        os.close(fd)
    os.chmod(path, 0o644)
    return path


def write_entry(output_dir: str | None = None) -> str:
    """Write the entry, defaulting to /output/entry.txt.

    ENTRY_OUTPUT_DIR overrides the directory (local testing). If /output
    is not writable outside the grader, fall back to ./output so a local
    run still produces the file instead of crashing.
    """
    validate(LINE)
    target = output_dir or os.environ.get("ENTRY_OUTPUT_DIR") or OUTPUT_DIR
    try:
        return _write_to(target)
    except PermissionError:
        if target != OUTPUT_DIR:
            raise
        return _write_to(os.path.join(os.getcwd(), "output"))


def main() -> None:
    write_entry()


if __name__ == "__main__":
    main()
