#!/usr/bin/env python3
"""Copy the one-line cat-name entry into the grader's output directory.

Reads entry.txt from the same directory as this script and writes an
identical copy to $MAKEFUN_OUTPUT_DIR/entry.txt. Only the standard library
is used and no network access happens. Anything unexpected — a missing
source file, an oversized file, non-plain-text content, a failed copy —
aborts with a loud error instead of producing a partial result.
"""

import hashlib
import os
import sys

MAX_BYTES = 1 * 1024 * 1024
SOURCE_NAME = "entry.txt"
OUTPUT_NAME = "entry.txt"


def die(message):
    """Print an error to stderr and exit non-zero."""
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(1)


def file_sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def looks_like_plain_text(data):
    """True when the bytes decode as UTF-8 and hold no NUL bytes."""
    if b"\x00" in data:
        return False
    try:
        data.decode("utf-8")
    except UnicodeDecodeError:
        return False
    return True


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, SOURCE_NAME)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        die("MAKEFUN_OUTPUT_DIR is not set")

    if not os.path.isfile(source):
        die(f"source file missing: {source}")

    size = os.path.getsize(source)
    if size > MAX_BYTES:
        die(f"source file is {size} bytes, over the {MAX_BYTES} byte limit")
    if size == 0:
        die("source file is empty")

    with open(source, "rb") as handle:
        data = handle.read()

    if not looks_like_plain_text(data):
        die("source file is not plain text")

    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, OUTPUT_NAME)
    with open(target, "wb") as handle:
        handle.write(data)

    if file_sha256(source) != file_sha256(target):
        die("copied file does not match the source byte for byte")

    print(f"wrote {target} ({size} bytes, sha256 {file_sha256(target)[:16]}...)")


if __name__ == "__main__":
    main()
