#!/usr/bin/env python3
"""Render entry.png for the news-image-20261206 magazine entry.

Pure stdlib. Tries to render via generate.py (Pillow); on ANY failure
falls back to copying the shipped entry.png next to this file.
Only the output FILE is chmodded (0644); never the output directory.
"""
import os
import shutil
import sys


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    target = os.environ.get("ENTRY_PNG") or os.path.join(out_dir, "entry.png")
    shipped = os.path.join(here, "entry.png")
    os.makedirs(os.path.dirname(target) or ".", exist_ok=True)

    rendered = False
    try:
        sys.path.insert(0, here)
        import generate

        generate.build(target)
        rendered = True
    except Exception:
        rendered = False

    if not rendered:
        os.makedirs(os.path.dirname(target) or ".", exist_ok=True)
        shutil.copyfile(shipped, target)

    try:
        os.chmod(target, 0o644)
    except Exception:
        pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
