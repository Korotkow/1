#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Homepage blocks: insert the "Fresh articles" teaser block and shrink the
four project-card covers on index.html.

Runs from the gh-pages checkout root (exec'ed by set_home_og.py, which
fix_mirror.py runs after the covers step). Idempotent:
- the fresh-articles block is guarded by the <!-- fresh-articles-section -->
  marker;
- the cover style swap is skipped when the new compact style is already
  present.
Exits non-zero when an expected replacement count does not match, so a
broken homepage is never committed.
"""
import os
import re
import sys

HOME = os.path.join(os.getcwd(), "index.html")
if not os.path.isfile(HOME):
    print("FATAL: homepage not found: %s" % HOME, file=sys.stderr)
    sys.exit(1)

with open(HOME, encoding="utf-8") as fh:
    content = fh.read()

# --- 1) shrink the four project-card covers -------------------------------
# The cards used full-bleed images (calc(100% + 4rem) with negative margins);
# the compact look keeps a 220px square cover at the top of each card.
OLD_STYLE = (
    'style="display:block;width:calc(100% + 4rem);height:auto;'
    'aspect-ratio:1/1;object-fit:cover;margin:-2rem -2rem 1.5rem;'
    'border-radius:3px 3px 0 0;"'
)
NEW_STYLE = (
    'style="display:block;width:220px;height:auto;aspect-ratio:1/1;'
    'object-fit:cover;margin:0 0 1.25rem;border-radius:4px;"'
)
OLD_ATTR = 'width="400" height="400"'
NEW_ATTR = 'width="220" height="220"'

n_old = content.count(OLD_STYLE)
n_new = content.count(NEW_STYLE)
if n_old:
    content = content.replace(OLD_STYLE, NEW_STYLE)
    print("HOME CARDS: shrunk %d cover images to 220px" % n_old)
elif n_new:
    print("HOME CARDS skipped: covers already at 220px")
else:
    print("FATAL: project-card cover style not found on homepage",
          file=sys.stderr)
    sys.exit(1)

# width/height attributes inside the four card <img> tags (dimension hints
# before CSS kicks in)
IMG_RE = re.compile(
    r'<img src="https://ipkorotkov\.online/covers/cover-'
    r'(?:messenger|analytics|boiler|php)\.webp"'
    r'(?:\s+alt="[^"]*")?\s+width="400" height="400"'
)
if IMG_RE.search(content):
    content, n_attr = IMG_RE.subn(
        lambda m: m.group(0).replace(OLD_ATTR, NEW_ATTR), content
    )
    print("HOME CARDS: width/height attributes updated on %d images" % n_attr)

# --- 2) fresh articles teaser block ---------------------------------------
MARK = "<!-- fresh-articles-section -->"
ARTICLES = [
    {
        "slug": "avtomatizaciya-malogo-biznesa-2026",
        "title": "Автоматизация малого бизнеса в 2026: пять задач, "
                 "которые стоит отдать скриптам",
        "date": "6 декабря 2026",
        "cover": "/blog/avtomatizaciya-malogo-biznesa-2026/cover.webp",
        "alt": "Обложка статьи об автоматизации малого бизнеса",
    },
    {
        "slug": "avtomatizaciya-otchetov-excel-python",
        "title": "Автоматизация отчётов и Excel на Python: "
                 "как перестать считать руками",
        "date": "5 декабря 2026",
        "cover": "/blog/avtomatizaciya-otchetov-excel-python/cover.webp",
        "alt": "Обложка статьи об автоматизации отчётов на Python",
    },
    {
        "slug": "zadachi-teryayutsya-v-rabochih-chatah",
        "title": "Задачи теряются в рабочих чатах. Почему так происходит "
                 "и как мессенджер это исправляет",
        "date": "4 декабря 2026",
        "cover": "/covers/cover-messenger.webp",
        "alt": "Обложка статьи о потерянных задачах в рабочих чатах",
    },
]

CARD_TPL = (
    '    <div class="kc-card" style="padding:2rem;border:1px solid '
    'rgba(17,17,17,.08);border-radius:4px;background:#fff;">\n'
    '      <img src="{cover}" alt="{alt}" width="220" height="220" '
    'loading="lazy" decoding="async" style="display:block;width:220px;'
    'height:auto;aspect-ratio:1/1;object-fit:cover;margin:0 0 1.25rem;'
    'border-radius:4px;" />\n'
    '      <p style="font-size:.75rem;letter-spacing:.06em;'
    'text-transform:uppercase;color:var(--wp--preset--color--accent-3);'
    'font-weight:600;margin-bottom:.5rem;">{date}</p>\n'
    '      <h3 class="kc-kicker" style="margin-bottom:1rem;'
    'font-size:1.05rem;font-weight:600;line-height:1.4;">{title}</h3>\n'
    '      <a href="{url}" class="kc-btn" style="display:inline-block;'
    'padding:.6rem 1.2rem;background:var(--wp--preset--color--contrast);'
    'color:var(--wp--preset--color--base);text-decoration:none;'
    'border-radius:4px;font-size:.9rem;font-weight:500;">Читать статью</a>\n'
    '    </div>\n'
)

if MARK in content:
    print("FRESH ARTICLES skipped: block already present")
else:
    main_count = content.count("</main>")
    if main_count != 1:
        print("FATAL: expected exactly one </main> on the homepage, got %d"
              % main_count, file=sys.stderr)
        sys.exit(1)
    cards = "\n".join(
        CARD_TPL.format(
            cover=a["cover"],
            alt=a["alt"],
            date=a["date"],
            title=a["title"],
            url="/blog/%s/" % a["slug"],
        )
        for a in ARTICLES
    )
    block = (
        MARK + "\n"
        '<div class="kc-section" style="margin-top:5rem;">\n'
        '  <h2 style="font-size:clamp(1.5rem,2.5vw,2rem);margin-bottom:.75rem;'
        'color:var(--wp--preset--color--contrast);font-weight:700;">'
        'Свежие статьи</h2>\n'
        '  <p style="max-width:700px;margin:0 0 2rem;'
        'color:var(--wp--preset--color--contrast);opacity:.7;line-height:1.6;">'
        'Практические разборы из блога: автоматизация, WordPress и работа '
        'с данными.</p>\n'
        '  <div class="kc-grid" style="grid-template-columns:repeat('
        'auto-fit,minmax(300px,1fr));gap:1.5rem;">\n'
        + cards
        + '  </div>\n'
        '</div>\n'
        '<!-- /fresh-articles-section -->\n'
    )
    content = content.replace("</main>", block + "</main>", 1)
    print("FRESH ARTICLES: block inserted before </main> (%d cards)"
          % len(ARTICLES))

with open(HOME, "w", encoding="utf-8") as fh:
    fh.write(content)
print("HOME BLOCKS done")
