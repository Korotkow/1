#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Swap the legacy 512x512 PNG og:image on the homepage for cover-main.webp.

Runs from the gh-pages checkout root, after the covers step of fix_mirror.py
has downloaded covers/cover-main.webp. Idempotent: nothing changes when both
og:image and twitter:image already point to the new cover.
"""
import os
import re
import sys

ROOT = os.getcwd()
HOME = os.path.join(ROOT, "index.html")
COVER = os.path.join(ROOT, "covers", "cover-main.webp")

OLD_URL = "https://ipkorotkov.online/wp-content/uploads/2026/11/browser_1217683.png"
NEW_URL = "https://ipkorotkov.online/covers/cover-main.webp"

OG_IMG_RE = re.compile(
    r"""<meta\s+property=["']og:image["']\s+content=["'][^"']+["']\s*/?>""",
    re.IGNORECASE,
)
OG_IMG_NEW = f'<meta property="og:image" content="{NEW_URL}" />'
OG_IMG_W_RE = re.compile(
    r"""<meta\s+property=["']og:image:width["']\s+content=["'][^"']+["']\s*/?>""",
    re.IGNORECASE,
)
OG_IMG_W_NEW = '<meta property="og:image:width" content="1200" />'
OG_IMG_H_RE = re.compile(
    r"""<meta\s+property=["']og:image:height["']\s+content=["'][^"']+["']\s*/?>""",
    re.IGNORECASE,
)
OG_IMG_H_NEW = '<meta property="og:image:height" content="1200" />'
OG_IMG_T_RE = re.compile(
    r"""<meta\s+property=["']og:image:type["']\s+content=["'][^"']+["']\s*/?>""",
    re.IGNORECASE,
)
OG_IMG_T_NEW = '<meta property="og:image:type" content="image/webp" />'
TW_IMG_RE = re.compile(
    r"""<meta\s+name=["']twitter:image["']\s+content=["'][^"']+["']\s*/?>""",
    re.IGNORECASE,
)
TW_IMG_NEW = f'<meta name="twitter:image" content="{NEW_URL}" />'


def main():
    if not os.path.isfile(COVER):
        print(f"FATAL: homepage cover not found: {COVER}", file=sys.stderr)
        return 1
    if not os.path.isfile(HOME):
        print(f"FATAL: homepage not found: {HOME}", file=sys.stderr)
        return 1

    with open(HOME, "r", encoding="utf-8") as fh:
        content = fh.read()

    if NEW_URL in content and OLD_URL not in content:
        print("SET_HOME_OG skipped: cover-main.webp already wired")
    else:
        replaced = 0
        for regex, new in (
            (OG_IMG_RE, OG_IMG_NEW),
            (OG_IMG_W_RE, OG_IMG_W_NEW),
            (OG_IMG_H_RE, OG_IMG_H_NEW),
            (OG_IMG_T_RE, OG_IMG_T_NEW),
            (TW_IMG_RE, TW_IMG_NEW),
        ):
            content, n = regex.subn(new, content)
            if n != 1:
                print(f"FATAL: expected exactly 1 match, got {n} for: {new}", file=sys.stderr)
                return 1
            replaced += n

        with open(HOME, "w", encoding="utf-8") as fh:
            fh.write(content)
        print(f"SET_HOME_OG ok: {replaced} meta tags updated")

    # --- homepage blocks: fresh articles + compact card covers -------------
    # home_blocks.py inserts the "Свежие статьи" teaser block and shrinks
    # the four project-card covers to 220px on index.html. Runs from the
    # gh-pages checkout root; main-repo is still present at this point
    # (the cleanup step of fix_mirror.py comes later).
    _hb = os.path.join(ROOT, "main-repo", "scripts", "home_blocks.py")
    if os.path.isfile(_hb):
        exec(compile(open(_hb, encoding="utf-8").read(), _hb, "exec"),
             {"__name__": "__main__"})
    else:
        print("HOME BLOCKS: script not found, skipping")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
