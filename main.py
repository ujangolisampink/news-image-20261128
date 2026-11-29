#!/usr/bin/env python3
"""Copy the finished front-page image into the Make.fun output directory.

Stdlib-only. Takes no arguments. Reads MAKEFUN_OUTPUT_DIR from the
environment (defaults to the current directory) and writes entry.png
there with mode 0644. Exits 0 on success.
"""

import os
import shutil
import sys


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", ".")
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    dst = os.path.join(out_dir, "entry.png")
    os.makedirs(out_dir, exist_ok=True)
    shutil.copyfile(src, dst)
    os.chmod(dst, 0o644)
    return 0


if __name__ == "__main__":
    sys.exit(main())
