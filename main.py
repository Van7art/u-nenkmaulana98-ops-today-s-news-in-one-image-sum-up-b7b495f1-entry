# "The Sunday World" — Today's News in One Image, 6 December 2026
#
# A program that writes one newspaper-style page (1024x1024 PNG) summing
# up the world news of Sunday 6 December 2026: one lead story (the Reko
# Diq mine siege in Pakistan) plus six smaller stories, each naming its
# source and the date 6 December 2026, and an "Also today" strip.
#
# The page is drawn by draw.py (PIL, flat vector-style scenes, no external
# assets, no network) and held in this repository as entry.png. This
# program runs with no network, so it simply copies that image to the
# output path; the same bytes are written on every run, so two runs are
# byte-identical.
#
# Run it outside the grader's container with:
#   mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py

import os
import shutil
import sys
from pathlib import Path

IMAGE_NAME = "entry.png"
MAX_BYTES = 1_048_576
MAX_SIDE = 1024


def main() -> int:
    here = Path(__file__).resolve().parent
    source = here / IMAGE_NAME
    # The grader runs the program in a container where /output is writable
    # and the repository is read-only; MAKEFUN_OUTPUT_DIR stands in for
    # /output when the program is run anywhere else.
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    target = out_dir / IMAGE_NAME
    if not source.is_file():
        print(f"missing image: {source}", file=sys.stderr)
        return 1
    out_dir.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)
    size = target.stat().st_size
    if size > MAX_BYTES:
        print(f"image too large: {size} > {MAX_BYTES} bytes",
              file=sys.stderr)
        return 1
    print(f"wrote {target} ({size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
