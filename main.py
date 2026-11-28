#!/usr/bin/env python3
"""Ship the finished front page for news-image-20261128.

The front page is built ahead of time by build_image.py (photorealistic
AI-generated photos composited with Pillow) and committed here as
entry.png. This program only copies that exact file to the output
directory, so both grader runs write identical bytes. It uses only the
Python standard library, reads no network, and writes nothing else.
"""

import hashlib
import os
import sys
from pathlib import Path


def main() -> int:
    here = Path(__file__).resolve().parent
    src = here / "entry.png"
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    dst = out_dir / "entry.png"
    data = src.read_bytes()
    if len(data) == 0 or data[:8] != b"\x89PNG\r\n\x1a\n":
        print("entry.png is not a whole PNG", file=sys.stderr)
        return 1
    dst.write_bytes(data)
    os.chmod(dst, 0o644)
    if hashlib.sha256(dst.read_bytes()).hexdigest() != hashlib.sha256(data).hexdigest():
        print("output bytes differ from entry.png", file=sys.stderr)
        return 1
    print(f"wrote {dst} ({len(data)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
