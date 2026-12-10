#!/usr/bin/env python3
"""Apply the unified dark theme across the static mirror (gh-pages).

1. Copies main-repo/assets/dark-neon.css into gh-pages/assets/ so every page
   loads it from the live domain.
2. Injects <link rel="stylesheet" href="/assets/dark-neon.css?v=VER"> right
   before </head> on every .html page. Idempotent: pages that already carry
   the dark-neon.css reference (any version) are skipped. Byte-safe: files
   are read/written as bytes, nothing is re-encoded.

Runs inside the fix-mirror workflow with cwd = gh-pages checkout, AFTER all
page generators (reopen_services, build_services), so freshly rebuilt pages
are themed too. Bump VER to force a refresh when the stylesheet changes.
"""
import glob
import os
import re
import shutil
import sys

VER = "20261210-1"
CSS_SRC = os.path.join("main-repo", "assets", "dark-neon.css")
LINK_B = ('<link rel="stylesheet" href="/assets/dark-neon.css?v=%s">' % VER).encode()
MARK_B = b"dark-neon.css"


def main():
    if not os.path.isfile(CSS_SRC):
        print("DARK THEME ABORT: source css missing: %s" % CSS_SRC)
        sys.exit(1)
    os.makedirs("assets", exist_ok=True)
    shutil.copyfile(CSS_SRC, os.path.join("assets", "dark-neon.css"))
    print("CSS published: assets/dark-neon.css (%d bytes, v%s)" % (
        os.path.getsize(os.path.join("assets", "dark-neon.css")), VER))

    files = sorted(glob.glob("**/*.html", recursive=True))
    injected = already = nohead = 0
    for f in files:
        try:
            with open(f, "rb") as fh:
                s = fh.read()
        except OSError as e:
            print("DARK THEME READ FAIL %s: %s" % (f, e))
            continue
        if MARK_B in s:
            already += 1
            continue
        m = re.search(rb"</head>", s, re.I)
        if not m:
            nohead += 1
            continue
        with open(f, "wb") as fh:
            fh.write(s[:m.start()] + LINK_B + b"\n" + s[m.start():])
        injected += 1
    print("Dark theme link: injected %d, already themed %d, no </head> %d, scanned %d" % (
        injected, already, nohead, len(files)))
    if injected == 0 and already == 0:
        print("DARK THEME ABORT: no html files processed")
        sys.exit(1)


main()
