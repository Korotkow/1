#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Homepage, blog & article cover blocks.

Runs from the gh-pages checkout root (exec'ed by set_home_og.py, which
fix_mirror.py runs after the covers step). Idempotent:

1. index.html — removes the <!-- fresh-articles-section --> teaser block
   if present (the block used to sit on the homepage; per Kostya 06.12 it
   belongs on the blog page instead). The compact 220px card covers stay.
2. blog/index.html — removes the legacy custom-card insertion (old
   <!-- fresh-articles-blog --> marker) if the mirror restored it, moves
   the "Новые материалы" section to the homepage (see part 6), and
   inserts the three latest articles at the top of the blog post list
   using the same wp-block-post markup the blog uses for its posts,
   marked <!-- fresh-posts-top --> (per Kostya 06.12).
3. blog/<slug>/index.html — caps the featured image inline style
   (aspect-ratio:8/5;width:100%;object-fit:cover;) at 800px, centered,
   so the hero cover no longer stretches across the whole viewport.
4. blog/index.html — drops the "Чертежи на заказ" card whose link points
   to a nonexistent page (404 on /blog/chertezhi-na-zakaz-kakie-dannye-
   nuzhny/), per Kostya 06.12 (now also stripped inside the moved
   section before it reaches the homepage).
5. blog/zadachi-teryayutsya-v-rabochih-chatah/index.html — drops the
   highlighted title tail " и как мессенджер это исправляет" per Kostya
   06.12.
6. index.html — inserts the moved "Новые материалы" section before
   </main>, marked <!-- new-articles-home -->, with a <style> block
   holding only the .new-articles rules copied live from the blog page
   (so the block keeps its styling without touching the CSS itself).

Exits non-zero when an expected replacement count does not match, so a
broken page is never committed.
"""
import os
import re
import sys

ROOT = os.getcwd()
DEAD_HREF = "/blog/chertezhi-na-zakaz-kakie-dannye-nuzhny/"

# --- shared article data --------------------------------------------------
ARTICLES = [
    {
        "slug": "avtomatizaciya-malogo-biznesa-2026",
        "title": "Автоматизация малого бизнеса в 2026: пять задач, "
                 "которые стоит отдать скриптам",
        "desc": "Рутина любого малого бизнеса: выгрузить цифры, сверить "
                "документы, собрать отчёт. Пять направлений, которые чаще "
                "всего закрываем и которые реально окупаются.",
        "img": "https://ipkorotkov.online/blog/"
               "avtomatizaciya-malogo-biznesa-2026/cover.webp",
        "w": 1280, "h": 768,
        "alt": "Обложка статьи об автоматизации малого бизнеса",
    },
    {
        "slug": "avtomatizaciya-otchetov-excel-python",
        "title": "Автоматизация отчётов и Excel на Python: "
                 "как перестать считать руками",
        "desc": "Python читает файлы Excel, приводит данные к единому виду "
                "и собирает готовый отчёт. Один раз настроили — дальше "
                "скрипт делает это сам, по расписанию.",
        "img": "https://ipkorotkov.online/blog/"
               "avtomatizaciya-otchetov-excel-python/cover.webp",
        "w": 1200, "h": 750,
        "alt": "Обложка статьи об автоматизации отчётов на Python",
    },
    {
        "slug": "zadachi-teryayutsya-v-rabochih-chatah",
        "title": "Задачи теряются в рабочих чатах. Почему так происходит",
        "desc": "«Перезвони заказчику», «собери отчёт до пятницы» — задачи "
                "спрятаны внутри сообщений и часто теряются: чат построен "
                "как лента. Как корпоративный мессенджер это исправляет.",
        "img": "https://ipkorotkov.online/covers/cover-messenger.webp",
        "w": 1200, "h": 1200,
        "alt": "Обложка статьи о потерянных задачах в рабочих чатах",
    },
]

# Same markup the blog listing uses for its own posts (wp-block-post
# cards), without the category/date fields the static article pages
# don't provide.
POST_TPL = (
    '<li class="wp-block-post post type-post status-publish format-standard '
    'has-post-thumbnail">\n'
    '\t\t\t\n'
    '\t\t\t<div class="wp-block-group has-global-padding is-layout-constrained '
    'wp-container-core-group-is-layout-bf39160e wp-block-group-is-layout-constrained" '
    'style="border-color:#e5eaf0;border-width:1px;border-radius:16px;padding-top:0;'
    'padding-right:0;padding-bottom:var(--wp--preset--spacing--40);padding-left:0">\n'
    '\t\t\t\t<figure class="wp-block-post-featured-image"><a href="{url}" '
    'target="_self" ><img width="{w}" height="{h}" src="{img}" '
    'class="attachment-post-thumbnail size-post-thumbnail wp-post-image" '
    'alt="{alt}" style="border-top-left-radius:16px;border-top-right-radius:16px;'
    'border-bottom-left-radius:0px;border-bottom-right-radius:0px;'
    'aspect-ratio:16/9;width:100%;object-fit:cover;" decoding="async" '
    'loading="lazy" /></a></figure>\n'
    '\t\t\t\t\n'
    '\t\t\t\t<div class="wp-block-group has-global-padding is-layout-constrained '
    'wp-container-core-group-is-layout-418d1e29 wp-block-group-is-layout-constrained" '
    'style="padding-left:var(--wp--preset--spacing--40);'
    'padding-right:var(--wp--preset--spacing--40)">\n'
    '\t\t\t\t\t<h2 style="color:#172033;line-height:1.3" class="wp-block-post-title '
    'has-text-color has-large-font-size"><a href="{url}" target="_self" >'
    '{title}</a></h2>\n'
    '\t\t\t\t\t<div style="color:#536174;font-size:14px;line-height:1.6" '
    'class="wp-block-post-excerpt has-text-color"><p '
    'class="wp-block-post-excerpt__excerpt">{desc}</p><p '
    'class="wp-block-post-excerpt__more-text"><a '
    'class="wp-block-post-excerpt__more-link" href="{url}">Читать далее</a></p></div>\n'
    '\t\t\t\t</div>\n'
    '\t\t\t\t\n'
    '\t\t\t</div>\n'
    '\t\t\t\n'
    '\t\t</li>'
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

# --- 2) blog page: legacy cleanup, move section, insert fresh posts -------
BLOG = os.path.join(ROOT, "blog", "index.html")
if not os.path.isfile(BLOG):
    print("FATAL: blog page not found: %s" % BLOG, file=sys.stderr)
    sys.exit(1)

with open(BLOG, encoding="utf-8") as fh:
    blog = fh.read()

blog_dirty = False

# 2a) legacy custom-card insertion (marker fresh-articles-blog): remove it
BLOG_MARK = "<!-- fresh-articles-blog -->"
if BLOG_MARK in blog:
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
    blog_dirty = True
    print("LEGACY CARDS: removed")
else:
    print("LEGACY CARDS skipped: not present")

# 2b) move the "Новые материалы" section to the homepage (part 6 inserts it)
SEC_OPEN = '<section class="new-articles">'
moved_section = None
custom_css_inner = ""
st = blog.find(".new-articles{")
if st != -1:
    s_start = blog.rfind("<style>", 0, st)
    s_end = blog.find("</style>", st)
    if s_start != -1 and s_end != -1:
        custom_css_inner = blog[s_start + len("<style>"):s_end]

if SEC_OPEN in blog:
    sec0 = blog.find(SEC_OPEN)
    sec1 = blog.find("</section>", sec0)
    if sec1 == -1:
        print("FATAL: new-articles section has no </section>", file=sys.stderr)
        sys.exit(1)
    sec1 += len("</section>")
    moved_section = blog[sec0:sec1]
    # the mirror restores the dead "Чертежи на заказ" card inside the
    # section on every rebuild — strip it before it reaches the homepage
    if DEAD_HREF in moved_section:
        dpos = moved_section.find('href="' + DEAD_HREF + '"')
        dstart = moved_section.rfind("<article", 0, dpos)
        dend = moved_section.find("</article>", dpos)
        if dstart == -1 or dend == -1:
            print("FATAL: cannot bound the dead card inside the moved section",
                  file=sys.stderr)
            sys.exit(1)
        moved_section = (moved_section[:dstart]
                         + moved_section[dend + len("</article>"):])
        print("MOVED SECTION: dead card dropped")
    blog = blog[:sec0] + blog[sec1:]
    blog_dirty = True
    print("NEW-ARTICLES SECTION: moved to the homepage (part 6)")
else:
    print("NEW-ARTICLES SECTION skipped: not found on blog")

# 2c) insert the three latest articles as wp-block-post cards on top
POST_MARK = "<!-- fresh-posts-top -->"
UL_ANCHOR = '<ul class="columns-2 wp-block-post-template'
if POST_MARK in blog:
    print("FRESH POSTS skipped: already inserted")
else:
    if blog.count(UL_ANCHOR) != 1:
        print("FATAL: expected exactly 1 post-template <ul>, got %d"
              % blog.count(UL_ANCHOR), file=sys.stderr)
        sys.exit(1)
    pos_ul = blog.find(UL_ANCHOR)
    pos_ins = blog.find(">", pos_ul) + 1
    cards = "\n".join(
        POST_TPL.format(
            url="https://ipkorotkov.online/blog/%s/" % a["slug"],
            img=a["img"], w=a["w"], h=a["h"], alt=a["alt"],
            title=a["title"], desc=a["desc"],
        )
        for a in ARTICLES
    )
    blog = blog[:pos_ins] + POST_MARK + "\n" + cards + "\n" + blog[pos_ins:]
    blog_dirty = True
    print("FRESH POSTS: 3 wp-block-post cards inserted")

if blog_dirty:
    with open(BLOG, "w", encoding="utf-8") as fh:
        fh.write(blog)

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
blog_path = BLOG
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

# the same tail may sit on the blog page (inserted card or elsewhere)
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

# --- 6) homepage: insert the moved "Новые материалы" section --------------
HOME_MARK = "<!-- new-articles-home -->"
if moved_section is None:
    print("HOME BLOCK skipped: new-articles section not found on blog")
elif HOME_MARK in content:
    print("HOME BLOCK skipped: already inserted")
else:
    pos_main = content.find("</main>")
    if content.count("</main>") != 1 or pos_main == -1:
        print("FATAL: expected exactly 1 </main> on the homepage",
              file=sys.stderr)
        sys.exit(1)

    def filter_css(css):
        segs = []
        i, n = 0, len(css)
        while i < n:
            b = css.find("{", i)
            if b == -1:
                break
            head = css[i:b]
            if head.lstrip().startswith("@media"):
                depth, k = 0, b
                while k < n:
                    if css[k] == "{":
                        depth += 1
                    elif css[k] == "}":
                        depth -= 1
                        if depth == 0:
                            break
                    k += 1
                if k >= n:
                    break
                keep = [r for r in re.findall(r"[^{}]+\{[^{}]*\}", css[b + 1:k])
                        if ".new-article" in r]
                if keep:
                    segs.append(head + "{" + "".join(keep) + "}")
                i = k + 1
            else:
                e = css.find("}", b)
                if e == -1:
                    break
                seg = css[i:e + 1]
                if ".new-article" in seg:
                    segs.append(seg)
                i = e + 1
        return segs

    rules = filter_css(custom_css_inner) if custom_css_inner else []
    style_html = "<style>" + "".join(rules) + "</style>" if rules else ""
    snippet = ("\n" + style_html + "\n" + HOME_MARK + "\n"
               + moved_section + "\n")
    content = content[:pos_main] + snippet + content[pos_main:]
    with open(HOME, "w", encoding="utf-8") as fh:
        fh.write(content)
    print("HOME BLOCK: Новые материалы inserted before </main>"
          " (%d css rules)" % len(rules))

print("HOME BLOCKS done")
