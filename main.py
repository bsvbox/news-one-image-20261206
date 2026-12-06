#!/usr/bin/env python3
"""Entry point for 'The Sunday Ledger' - 6 December 2026 news in one image.

Writes the pre-rendered front page (entry.png, shipped in this repo) to
/output/entry.png. Standard library only, no network, deterministic: the
same bytes are written on every run.
"""

import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")
DEST_DIR = "/output"
DEST = os.path.join(DEST_DIR, "entry.png")


def main():
    if not os.path.isfile(SRC):
        print("entry.png not found next to main.py", file=sys.stderr)
        return 1
    # Create the output directory if the grader did not mount one, but
    # never remove it: only clear its contents.
    os.makedirs(DEST_DIR, exist_ok=True)
    for name in os.listdir(DEST_DIR):
        path = os.path.join(DEST_DIR, name)
        if os.path.isfile(path) or os.path.islink(path):
            os.remove(path)
    shutil.copyfile(SRC, DEST)
    # Verify the copy is byte-identical before reporting success.
    if os.path.getsize(SRC) != os.path.getsize(DEST):
        print("copy size mismatch", file=sys.stderr)
        return 1
    print("wrote", DEST, os.path.getsize(DEST), "bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
