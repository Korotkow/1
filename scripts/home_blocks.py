#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Homepage, blog & article cover blocks.

Runs from the gh-pages checkout root (exec'ed by set_home_og.py, which
fix_mirror.py runs after the covers step). Idempotent:

1. index.html — removes the <!-- fresh-articles-section --> teaser block
   if present (the block used to sit on the homepage; per Kostya 06.12 it
   belongs on the blog page instead). The compact 220px card covers stay.
2. blog/index.html — reverts the earlier insertion: removes the three
   blog-post cards and the <!-- fresh-articles-blog --> marker from the
   "Новые материалы" block (per Kostya 06.12: undo the insertion). The
   pre-existing card (3D-моделирование) stays.
3. blog/<slug>/index.html — caps the featured image inline style
   (aspect-ratio:8/5;width:100%;object-fit:cover;) at 800px, centered,
   so the hero cover no longer stretches across the whole viewport.
4. blog/index.html — drops the "Чертежи на заказ" card whose link points
   to a nonexistent page (404 on /blog/chertezhi-na-zakaz-kakie-dannye-
   nuzhny/), per Kostya 06.12.
5. blog/zadachi-teryayutsya-v-rabochih-chatah/index.html — drops the
   highlighted title tail " и как мессенджер это исправляет" per Kostya
   06.12 (also updated in the ARTICLES card above).

Exits non-zero when an expected replacement count does not match, so a
broken page is never committed.
"""
import os
import re
import sys

ROOT = os.getcwd()

# --- shared article data --------------------------------------------------
ARTICLES = [
    {
        "slug": "avtomatizaciya-malogo-biznesa-2026",
        "title": "Автоматизация малого бизнеса в 2026: пять задач, "
                 "которые стоит отдать скриптам",
        "desc": "Рутина любого малого бизнеса: выгрузить цифры, сверить "
                "документы, собрать отчёт. Пять направлений, которые чаще "
                "всего закрываем и которые реально окупаются.",
        "cover": "/blog/avtomatizaciya-malogo-biznesa-2026/cover.webp",
        "alt": "Обложка статьи об автоматизации малого бизнеса",
    },
    {
        "slug": "avtomatizaciya-otchetov-excel-python",
        "title": "Автоматизация отчётов и Excel на Python: "
                 "как перестать считать руками",
        "desc": "Python читает файлы Excel, приводит данные к единому виду "
                "и собирает готовый отчёт. Один раз настроили — дальше "
                "скрипт делает это сам, по расписанию.",
        "cover": "/blog/avtomatizaciya-otchetov-excel-python/cover.webp",
        "alt": "Обложка статьи об автоматизации отчётов на Python",
    },
    {
        "slug": "zadachi-teryayutsya-v-rabochih-chatah",
        "title": "Задачи теряются в рабочих чатах. Почему так происходит",
        "desc": "«Перезвони заказчику», «собери отчёт до пятницы» — задачи "
                "спрятаны внутри сообщений и часто теряются: чат построен "
                "как лента. Как корпоративный мессенджер это исправляет.",
        "cover": "/covers/cover-messenger.webp",
        "alt": "Обложка статьи о потерянных задачах в рабочих чатах",
    },
]

HOME_TPL = (
    '<article class="new-article">\n'
    '<a href="/blog/{slug}/"><img src="{cover}" alt="{alt}" loading="lazy"></a>\n'
    '<h3><a href="/blog/{slug}/">{title}</a></h3>\n'
    '<p>{desc}</p>\n'
    '<a href="/blog/{slug}/">Читать статью →</a>\n'
    '</article>'
)

# --- 1) homepage: keep the compact covers, drop the teaser block ----------
HOME = os.path.join(ROOT, "index.html")
if os.path.isfile(HOME):
    with open(HOME, encoding="utf-8") as fh:
        content = fh.read()

    MARK = "<!-- fresh-articles-section -->"
    END_MARK = "<!-- /fresh-articles-section -->"
    if MARK in content:
        start = content.find(MARK)
        end = content.find(END_MARK)
        if end == -1 or end < start:
            print("FATAL: fresh-articles-section on homepage has no end marker",
                  file=sys.stderr)
            sys.exit(1)
        content = content[:start] + content[end + len(END_MARK):]
        with open(HOME, "w", encoding="utf-8") as fh:
            fh.write(content)
        print("FRESH ARTICLES: teaser block removed from homepage")
    else:
        print("FRESH ARTICLES skipped: not on homepage anymore")
else:
    print("FATAL: homepage not found: %s" % HOME, file=sys.stderr)
    sys.exit(1)

# --- 2) blog page: revert the fresh-articles insertion (Kostya 06.12) -----
BLOG = os.path.join(ROOT, "blog", "index.html")
if not os.path.isfile(BLOG):
    print("FATAL: blog page not found: %s" % BLOG, file=sys.stderr)
    sys.exit(1)

with open(BLOG, encoding="utf-8") as fh:
    blog = fh.read()

BLOG_MARK = "<!-- fresh-articles-blog -->"
if BLOG_MARK not in blog:
    print("FRESH BLOG skipped: nothing inserted")
else:
    anchor = '<div class="new-articles-grid">'
    seg_start = blog.find(BLOG_MARK)
    if (seg_start - 1 - len(anchor) < 0
            or blog[seg_start - 1] != "\n"
            or blog[seg_start - 1 - len(anchor):seg_start - 1] != anchor):
        print("FATAL: unexpected structure before fresh-articles-blog marker",
              file=sys.stderr)
        sys.exit(1)
    pos = seg_start
    for a in ARTICLES:
        a_start = blog.find('<article class="new-article">', pos)
        a_end = blog.find("</article>", a_start)
        if a_start == -1 or a_end == -1 or a["slug"] not in blog[a_start:a_end]:
            print("FATAL: inserted card for %s not found" % a["slug"],
                  file=sys.stderr)
            sys.exit(1)
        pos = a_end + len("</article>")
    blog = blog[:seg_start - 1] + blog[pos:]
    with open(BLOG, "w", encoding="utf-8") as fh:
        fh.write(blog)
    print("FRESH BLOG: insertion reverted (3 cards removed)")

# --- 3) article pages: cap the featured image at 800px, centered ----------
COVER_OLD = "aspect-ratio:8/5;width:100%;object-fit:cover;"
COVER_NEW = ("aspect-ratio:8/5;width:100%;max-width:800px;"
             "object-fit:cover;display:block;margin-inline:auto;")
COVER_TAG = 'class="attachment-post-thumbnail size-post-thumbnail wp-post-image"'

blog_dir = os.path.join(ROOT, "blog")
if not os.path.isdir(blog_dir):
    print("FATAL: blog directory not found: %s" % blog_dir, file=sys.stderr)
    sys.exit(1)

patched, skipped, alien = 0, 0, 0
for name in sorted(os.listdir(blog_dir)):
    page = os.path.join(blog_dir, name, "index.html")
    if not os.path.isfile(page):
        continue
    with open(page, encoding="utf-8") as fh:
        doc = fh.read()
    if COVER_NEW in doc:
        skipped += 1
        continue
    if COVER_OLD not in doc or COVER_TAG not in doc:
        alien += 1
        continue
    if doc.count(COVER_OLD) != 1:
        print("FATAL: expected exactly 1 featured style in %s, got %d"
              % (page, doc.count(COVER_OLD)), file=sys.stderr)
        sys.exit(1)
    doc = doc.replace(COVER_OLD, COVER_NEW, 1)
    with open(page, "w", encoding="utf-8") as fh:
        fh.write(doc)
    patched += 1

print("COVER CAP: %d patched, %d skipped, %d untouched" % (patched, skipped, alien))

# --- 4) blog page: drop the card linking to a nonexistent page ------------
DEAD_HREF = "/blog/chertezhi-na-zakaz-kakie-dannye-nuzhny/"
blog_path = os.path.join(ROOT, "blog", "index.html")
with open(blog_path, encoding="utf-8") as fh:
    blog_doc = fh.read()
if DEAD_HREF in blog_doc:
    pos = blog_doc.find('href="' + DEAD_HREF + '"')
    start = blog_doc.rfind("<article", 0, pos)
    end = blog_doc.find("</article>", pos)
    if start == -1 or end == -1:
        print("FATAL: cannot bound the dead card article", file=sys.stderr)
        sys.exit(1)
    if 'class="new-article"' not in blog_doc[start:start + 60]:
        print("FATAL: dead card is not a new-article block", file=sys.stderr)
        sys.exit(1)
    blog_doc = blog_doc[:start] + blog_doc[end + len("</article>"):]
    with open(blog_path, "w", encoding="utf-8") as fh:
        fh.write(blog_doc)
    print("DEAD CARD: removed (Чертежи на заказ)")
else:
    print("DEAD CARD skipped: not present")

# --- 5) article page: drop the tail the author highlighted ----------------
TAIL = " и как мессенджер это исправляет"
ZADACHI_PAGE = os.path.join(ROOT, "blog", "zadachi-teryayutsya-v-rabochih-chatah", "index.html")
if os.path.isfile(ZADACHI_PAGE):
    with open(ZADACHI_PAGE, encoding="utf-8") as fh:
        zad = fh.read()
    n = zad.count(TAIL)
    if n:
        zad = zad.replace(TAIL, "")
        with open(ZADACHI_PAGE, "w", encoding="utf-8") as fh:
            fh.write(zad)
        print("ZADACHI TITLE: tail removed in %d places" % n)
    else:
        print("ZADACHI TITLE skipped: tail already gone")
else:
    print("ZADACHI TITLE skipped: page not found (non-fatal)")

# the same tail may sit in the /blog/ card inserted earlier
with open(BLOG, encoding="utf-8") as fh:
    blog_doc2 = fh.read()
nb = blog_doc2.count(TAIL)
if nb:
    blog_doc2 = blog_doc2.replace(TAIL, "")
    with open(BLOG, "w", encoding="utf-8") as fh:
        fh.write(blog_doc2)
    print("BLOG TITLE: tail removed in %d places" % nb)
else:
    print("BLOG TITLE skipped: tail already gone")

print("HOME BLOCKS done")
