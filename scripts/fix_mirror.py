#!/usr/bin/env python3
"""One-shot fix for the static mirror of ipkorotkov.online (gh-pages branch).

Fixes:
1. Inserts a "Портфолио" item into BOTH navigation blocks (desktop + mobile
   overlay) of every page, right after the "Блог" item (idempotent: skips
   pages where the item is already present).
2. Removes dead <link> endpoints that only work on a live WordPress host:
   wp-json (REST/oembed/EditURI) and xmlrpc.php?rsd.
3. Removes siteleads and google-site-kit script/style tags (lead popup and
   analytics providers are backend-only and reference 404 files).
4. Restores missing assets referenced by pages:
   - Twenty Twenty-Five theme fonts (Manrope, Fira Code);
   - WordPress core JS dist files (hooks, i18n, dom-ready, interactivity,
     navigation view) needed for the menu/submenus.
5. Creates sitemap_index.xml (referenced by robots.txt but 404) and rebuilds
   sitemap.xml from the current sub-sitemaps (drops stale SPA-era URLs).
6. Regenerates missing WordPress image sizes (the -WxH thumbnails referenced
   by srcset attributes) from the largest available file of the same image.
   This fills the 404s that make portfolio/blog cards render without images.
7. Audits remaining local asset references and prints any still-missing files.
8. Cleans up the temporary main-repo checkout so it is never committed into
   gh-pages (a gitlink without .gitmodules breaks the Pages build).
9. Removes the Jetpack stats inline code that some scraped pages carried
   WITHOUT a <script> wrapper (rendered as visible text at the page bottom).
10. Anchors blog posts to the services section: redirects old (now-dead)
    /uslugi/<slug>/ links inside posts to the closest live services page,
    and appends a small CTA block to posts whose <main> has no live services
    link (matched by post slug, idempotent).
11. Publishes images (covers) listed in scripts/covers.json: downloads each
    one from its public Yandex Disk link and commits it into gh-pages, so
    new artwork never has to be uploaded to GitHub manually.
12. Ad label on the homepage "Новые материалы" teasers block removed
    (Kostya 07.12: the label is no longer wanted; build_blog also cleans
    any leftovers).
13. Runs scripts/reopen_services.py from main-repo first: restores the
    closed service sections (1C, app publishing, 3D by photo, 3D fixes),
    rebuilds the /uslugi/ catalog cards 05-08 and restores the 4 missing
    page-sitemap URLs. Aborts before committing if that script reports
    failures, so a broken mirror is never pushed.
14. Publishes a "source code on GitHub" section on /portfolio/ linking
    to the open repositories (idempotent; older version replaced).
15. Runs tools/build-services/build_services.py from main-repo: generates
    5 new service pages (1C export, Metrika, Direct, AI automation,
    marketplace cards) from the existing page template, updates the
    /uslugi/ catalog links and post-sitemap.xml. Aborts on any mismatch.
"""
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.parse
import urllib.request

BASE = "https://ipkorotkov.online"

BLOG_ANCHOR = (
    '<a class="wp-block-navigation-item__content"  href="%s/blog/">'
    '<span class="wp-block-navigation-item__label">Блог</span></a></li>' % BASE
)
PORTFOLIO_LI = (
    '<li class="wp-block-navigation-item wp-block-navigation-link">'
    '<a class="wp-block-navigation-item__content"  href="%s/portfolio/">'
    '<span class="wp-block-navigation-item__label">Портфолио</span></a></li>' % BASE
)

RE_DEAD_LINK = re.compile(r"<link\b[^>]*\b(?:wp-json|xmlrpc)[^>]*>\s*", re.I)
RE_SCRIPT_PLUGIN = re.compile(
    r"<script\b[^>]*\b(?:siteleads|google-site-kit|googlesitekit)[^>]*>.*?</script>\s*", re.I | re.S
)
RE_LINK_PLUGIN = re.compile(
    r"<link\b[^>]*\b(?:siteleads|google-site-kit|googlesitekit)[^>]*>\s*", re.I
)
RE_STYLE_PLUGIN = re.compile(
    r"<style\b[^>]*\bsiteleads[^>]*>.*?</style>\s*", re.I | re.S
)
RE_CSS_URL = re.compile(
    r"url\(\s*[\"']?(https://ipkorotkov\.online/[^)\"']+)[\"']?\s*\)"
)

# Jetpack contact form is backend-only: on the static mirror POST returns 405.
# The live static FormSubmit form on /contacts/ is installed separately by
# install_contact_form.py and must NOT be replaced. Jetpack form markup is no
# longer replaced with the contacts note (the dead Jetpack forms were removed
# from the mirror earlier; new Jetpack forms do not exist on gh-pages).
RE_JP_TAG = re.compile(
    r"<(?:script|link)\b[^>]*(?:jetpack-forms|grunion|jetpack-stats)[^>]*>\s*", re.I
)
RE_JP_SCRIPT = re.compile(
    r"<script\b[^>]*jetpack-stats-js-before[^>]*>.*?</script>\s*", re.I | re.S
)
# Some scraped pages carried the Jetpack stats inline code WITHOUT a <script>
# wrapper, so browsers rendered it as visible text at the bottom of the page.
# It is matched and removed only AFTER the tagged variants are gone, so a
# well-formed inline script is never damaged by this pattern.
RE_JP_STATS_BARE = re.compile(
    r"[ \t]*_stq = window\._stq \|\| \[\];.*?//#\s*sourceURL=jetpack-stats-js-before[ \t\r\n]*",
    re.S,
)

# (source URL, destination path inside gh-pages)
DOWNLOADS = [
    ("https://core.svn.wordpress.org/trunk/wp-includes/js/dist/hooks.min.js",
     "wp-includes/js/dist/hooks.min.js"),
    ("https://core.svn.wordpress.org/trunk/wp-includes/js/dist/i18n.min.js",
     "wp-includes/js/dist/i18n.min.js"),
    ("https://core.svn.wordpress.org/trunk/wp-includes/js/dist/dom-ready.min.js",
     "wp-includes/js/dist/dom-ready.min.js"),
    ("https://core.svn.wordpress.org/trunk/wp-includes/js/dist/script-modules/interactivity/index.min.js",
     "wp-includes/js/dist/script-modules/interactivity/index.min.js"),
    ("https://core.svn.wordpress.org/trunk/wp-includes/js/dist/script-modules/block-library/navigation/view.min.js",
     "wp-includes/js/dist/script-modules/block-library/navigation/view.min.js"),
    ("https://raw.githubusercontent.com/WordPress/twentytwentyfive/trunk/assets/fonts/manrope/Manrope-VariableFont_wght.woff2",
     "wp-content/themes/twentytwentyfive/assets/fonts/manrope/Manrope-VariableFont_wght.woff2"),
    ("https://raw.githubusercontent.com/WordPress/twentytwentyfive/trunk/assets/fonts/fira-code/FiraCode-VariableFont_wght.woff2",
     "wp-content/themes/twentytwentyfive/assets/fonts/fira-code/FiraCode-VariableFont_wght.woff2"),
]

SUB_SITEMAPS = [
    "page-sitemap.xml",
    "post-sitemap.xml",
    "category-sitemap.xml",
    "author-sitemap.xml",
    "post_tag-sitemap.xml",
]

# --- reopen closed service sections (one-shot) ---------------------------
# scripts/reopen_services.py (in main) restores the closed service pages
# (1C, app publishing, 3D by photo, 3D fixes), rebuilds the /uslugi/
# catalog cards 05-08 and restores the missing page-sitemap URLs.
# Aborts before committing if the script reports failures, so a broken
# mirror is never pushed.
_r = subprocess.run(
    [sys.executable, os.path.join("main-repo", "scripts", "reopen_services.py"), "."],
    capture_output=True, text=True,
)
print(_r.stdout)
if _r.stderr:
    print(_r.stderr)
if _r.returncode != 0:
    print("REOPEN FAILED - aborting so the mirror is not committed broken")
    sys.exit(1)

# --- generate new service pages (one-shot) -------------------------------
# tools/build-services/build_services.py (in main) creates the 5 new
# service pages from the existing template, updates the /uslugi/ catalog
# links and post-sitemap.xml. Aborts before committing on any mismatch.
_r2 = subprocess.run(
    [sys.executable, os.path.join("main-repo", "tools", "build-services", "build_services.py"), "."],
    capture_output=True, text=True,
)
print(_r2.stdout)
if _r2.stderr:
    print(_r2.stderr)
if _r2.returncode != 0:
    print("BUILD SERVICES FAILED - aborting so the mirror is not committed broken")
    sys.exit(1)


# --- add Open Graph image to the five new analytics service pages --------
# Runs after build_services.py creates the target pages and before cleanup.
# The helper is idempotent and aborts the mirror run if any target is missing.
subprocess.run(
    [sys.executable, os.path.join("main-repo", "scripts", "add_og_image.py")],
    check=True,
)

html_files = sorted(
    f for f in set(glob.glob("**/*.html", recursive=True))
    if not f.startswith("main-repo/") and os.path.isfile(f)
)

nav_stats = {}
link_removed = 0
script_removed = 0
jp_tag_removed = 0
for f in html_files:
    with open(f, encoding="utf-8", errors="replace") as fh:
        s = fh.read()
    orig = s
    n_nav = s.count(BLOG_ANCHOR)
    already = (BLOG_ANCHOR + PORTFOLIO_LI) in s
    if n_nav and not already:
        s = s.replace(BLOG_ANCHOR, BLOG_ANCHOR + PORTFOLIO_LI)
        nav_stats[f] = n_nav
    s, n1 = RE_DEAD_LINK.subn("", s)
    s, n2 = RE_SCRIPT_PLUGIN.subn("", s)
    s, n3 = RE_STYLE_PLUGIN.subn("", s)
    s, n4 = RE_LINK_PLUGIN.subn("", s)
    link_removed += n1 + n4
    script_removed += n2 + n3
    s, n6 = RE_JP_TAG.subn("", s)
    s, n7 = RE_JP_SCRIPT.subn("", s)
    s, n8 = RE_JP_STATS_BARE.subn("", s)
    jp_tag_removed += n6 + n7 + n8
    if s != orig:
        with open(f, "w", encoding="utf-8") as fh:
            fh.write(s)

print("HTML files total: %d" % len(html_files))
print("Pages with nav patched: %d (skipped, already have portfolio item: %d)"
      % (len(nav_stats), len(html_files) - len(nav_stats)))
no_nav = [f for f in html_files if f not in nav_stats]
for f in no_nav[:20]:
    print("  untouched: %s" % f)
print("Dead <link> tags removed: %d" % link_removed)
print("Plugin script/style tags removed: %d" % script_removed)
print("Jetpack form tags removed: %d" % jp_tag_removed)

# --- ad label on the "Новые материалы" block removed (Kostya 07.12):
# the label is no longer wanted on the homepage teasers.
# --- portfolio: source code on GitHub block --------------------------------
# Adds a small section to /portfolio/ linking to the open GitHub
# repositories: the site pipeline, the Python MP3 player, the Unreal game
# sources, the Wordstat parser and the boiler manual generator.
# Idempotent: if an older version of the block is already present it is
# replaced with the current one.
PORTFOLIO_MARK = "<!-- github-source-code-block -->"
PORTFOLIO_CODE = (
    PORTFOLIO_MARK + "\n"
    '<h2 class="wp-block-heading">Исходный код — GitHub</h2>\n\n'
    '<p class="wp-block-paragraph">Ключевые проекты открыты в репозиториях '
    'GitHub — можно посмотреть, как всё устроено изнутри:</p>\n\n'
    '<ul class="wp-block-list">\n'
    '<li><a href="https://github.com/Korotkow/1">Korotkow/1</a> — сайт '
    'ipkorotkov.online и скрипты конвейера на Python (GitHub Actions): '
    'автоматическая публикация страниц и статей, восстановление услуг, '
    'обложки и форма заявки.</li>\n'
    '<li><a href="https://github.com/Korotkow/1/blob/main/mp3_player.py">'
    'MP3-плеер на Python</a> — десктопный плеер: библиотека треков, '
    'воспроизведение, сканирование папок.</li>\n'
    '<li><a href="https://github.com/Korotkow/1/tree/main/Source">'
    'NetShooter — игра на Unreal Engine</a> — исходники игрового проекта '
    'в открытом доступе.</li>\n'
    '<li><a href="https://github.com/Korotkow/Parser">Korotkow/Parser</a> — '
    'парсер частотности поисковых запросов через Yandex Cloud API: '
    'лимиты запросов, повторные попытки, выгрузка в CSV и JSON.</li>\n'
    '<li><a href="https://github.com/Korotkow/oshibkikotla">'
    'Korotkow/oshibkikotla</a> — генератор справочника «Ошибки газовых '
    'котлов»: статический сайт собирается скриптом из таблиц данных.</li>\n'
    '<li>Полный список открытых проектов: '
    '<a href="https://github.com/Korotkow">github.com/Korotkow</a>.</li>\n'
    '</ul>\n'
)
PORTFOLIO_BLOCK_RE = re.compile(re.escape(PORTFOLIO_MARK) + r".*?</ul>", re.S)
_p_done = 0
if os.path.isfile("portfolio/index.html"):
    with open("portfolio/index.html", encoding="utf-8", errors="replace") as _fh:
        _ps = _fh.read()
    if PORTFOLIO_MARK in _ps:
        _ps = PORTFOLIO_BLOCK_RE.sub(lambda _m: PORTFOLIO_CODE, _ps, count=1)
        with open("portfolio/index.html", "w", encoding="utf-8") as _fh:
            _fh.write(_ps)
        _p_done = 1
    elif "</main>" in _ps:
        _ps = _ps.replace("\n</main>", "\n\n" + PORTFOLIO_CODE + "\n</main>", 1)
        with open("portfolio/index.html", "w", encoding="utf-8") as _fh:
            _fh.write(_ps)
        _p_done = 1
print('Portfolio "source code on GitHub" block updated/added: %d' % _p_done)

# --- posts without services links: add a CTA block -----------------------
# Anchors each blog post to the matching services page, so readers can go
# straight from an article to ordering the related work. Skips posts that
# already reference /uslugi/ inside <main> (idempotent).
USLUG_SERVICES = [
    (r"vps|vpn", "servery-vps-vpn", "серверы, VPS и VPN"),
    (r"sozdanie-sajta|wordpress", "sozdanie-sajtov", "создание сайтов и WordPress"),
    (r"(?:^|/)1s|sverka|bankovskih", "1s-avtomatizaciya-ucheta", "услуги по 1С"),
    (r"prilozhenie|google-play", "publikaciya-prilozhenij", "публикация приложений"),
    (r"pars|monitoring|dannyh|prajs|excel|pochtu|fajlov|marketplejs|zayavok|otchet|skladsk",
     "parsing-obrabotka-dannyh", "парсинг и обработка данных"),
]
USLUG_DEFAULT = ("programmirovanie-avtomatizaciya", "программирование и автоматизация")
USLUG_VALID = {
    "1s-avtomatizaciya-ucheta", "3d-modelirovanie", "parsing-obrabotka-dannyh",
    "programmirovanie-avtomatizaciya", "publikaciya-prilozhenij",
    "servery-vps-vpn", "sozdanie-sajtov",
}
# Old service slugs referenced by scraped posts no longer exist on the live
# site; redirect them to the closest current services page.
BROKEN_USLUG_MAP = {
    "udalyonnoe-upravlenie-bpla": "programmirovanie-avtomatizaciya",
}
RE_MAIN_BLOCK = re.compile(r"<main\b.*?</main>", re.S)
RE_USLUG_REF = re.compile(r"/uslugi/([a-z0-9-]+)/")
# CTA services block appended by this fixer: matched so a block is never
# added twice (older runs without the guard stacked several identical
# blocks in the same post; the dedupe below collapses them back to one).
RE_CTA_BLOCK = re.compile(
    r'<section style="margin-top:2rem;padding:1rem 1\.25rem;'
    r'border:1px solid #cfd8dc;border-radius:12px;">\s*'
    r'<p style="margin:0;"><strong>Нужна помощь по теме статьи\?</strong>'
    r'.*?</section>\s*',
    re.S,
)

def uslug_match(slug):
    for pat, uslug_slug, title in USLUG_SERVICES:
        if re.search(pat, slug):
            return uslug_slug, title
    return USLUG_DEFAULT

cta_added = cta_skipped = cta_deduped = 0
broken_fixed = 0
if os.path.exists("post-sitemap.xml"):
    post_urls = [
        u.strip() for u in re.findall(r"<loc>([^<]+)</loc>", open("post-sitemap.xml", encoding="utf-8").read())
        if "/wp-content/" not in u and "/blog" not in u
    ]
    for u in post_urls:
        path = urllib.parse.unquote(u[len(BASE):].lstrip("/"))
        if not os.path.isfile(path):
            path = path.rstrip("/") + "/index.html"
            if not os.path.isfile(path):
                continue
        slug = path.rsplit("/", 1)[-1].replace("index.html", "").strip("/")
        with open(path, encoding="utf-8", errors="replace") as fh:
            s = fh.read()
        orig_s = s
        n_broken = 0
        for old_slug, target in BROKEN_USLUG_MAP.items():
            n_broken += s.count("/uslugi/%s/" % old_slug)
            s = s.replace("/uslugi/%s/" % old_slug, "/uslugi/%s/" % target)
        broken_fixed += n_broken
        # Collapse repeated CTA blocks stacked by earlier runs into one.
        cta_blocks = RE_CTA_BLOCK.findall(s)
        if len(cta_blocks) > 1:
            s = RE_CTA_BLOCK.sub("", s)
            _i = s.rfind("</main>")
            if _i != -1:
                s = s[:_i] + cta_blocks[0] + s[_i:]
            else:
                s = s + cta_blocks[0]
            cta_deduped += 1
        m = RE_MAIN_BLOCK.search(s)
        ref_slugs = set(RE_USLUG_REF.findall(m.group(0))) if m else set()
        if not m or not (ref_slugs & USLUG_VALID):
            cta_skipped += 1
            if s != orig_s:
                with open(path, "w", encoding="utf-8") as fh:
                    fh.write(s)
            continue
        if cta_blocks:
            # block already present (possibly deduped above) — never add again
            cta_skipped += 1
            if s != orig_s:
                with open(path, "w", encoding="utf-8") as fh:
                    fh.write(s)
            continue
        uslug_slug, title = uslug_match(slug)
        cta = (
            '<section style="margin-top:2rem;padding:1rem 1.25rem;border:1px solid #cfd8dc;border-radius:12px;">'
            '<p style="margin:0;"><strong>Нужна помощь по теме статьи?</strong> '
            'Посмотрите услугу <a href="https://ipkorotkov.online/uslugi/%s/">%s</a> — '
            'или <a href="https://t.me/+79641519362">напишите в Telegram</a>.</p>'
            "</section>\n"
        ) % (uslug_slug, title)
        i = s.rfind("</main>")
        if i == -1:
            cta_skipped += 1
            continue
        s = s[:i] + cta + s[i:]
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(s)
        cta_added += 1
print("Posts CTA services blocks added: %d (skipped: %d, deduped: %d)"
      % (cta_added, cta_skipped, cta_deduped))
print("Broken /uslugi/ links redirected: %d" % broken_fixed)

# --- sitemap_index.xml + rebuilt sitemap.xml -----------------------------
pairs = []
for name in SUB_SITEMAPS:
    if not os.path.exists(name):
        print("WARN: missing sub-sitemap %s" % name)
        continue
    with open(name, encoding="utf-8") as fh:
        txt = fh.read()
    for loc, lastmod in re.findall(
        r"<loc>([^<]+)</loc>(?:\s*<lastmod>([^<]*)</lastmod>)?", txt
    ):
        pairs.append((loc.strip(), (lastmod or "").strip()))

union = {}
for loc, lastmod in pairs:
    if loc in union:
        if lastmod > union[loc]:
            union[loc] = lastmod
    else:
        union[loc] = lastmod

# make sure portfolio is present in page-sitemap.xml
if os.path.exists("page-sitemap.xml") and "/portfolio/" not in open("page-sitemap.xml", encoding="utf-8").read():
    ps = open("page-sitemap.xml", encoding="utf-8").read()
    ps = ps.replace("</urlset>", "\t<url><loc>%s/portfolio/</loc><lastmod>2026-12-03T04:12:00+00:00</lastmod></url>\n</urlset>" % BASE)
    open("page-sitemap.xml", "w", encoding="utf-8").write(ps)
    union[BASE + "/portfolio/"] = "2026-12-03T04:12:00+00:00"
    print("Added /portfolio/ to page-sitemap.xml")

index_xml = (
    '<?xml version="1.0" encoding="UTF-8"?>\n'
    '<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "".join(
        "\t<sitemap><loc>%s/%s</loc></sitemap>\n" % (BASE, name) for name in SUB_SITEMAPS if os.path.exists(name)
    )
    + "\t<sitemap><loc>%s/sitemap.xml</loc></sitemap>\n" % BASE
    + "</sitemapindex>\n"
)
open("sitemap_index.xml", "w", encoding="utf-8").write(index_xml)
print("sitemap_index.xml written")

def order_key(loc):
    return (loc != BASE + "/", loc)

sorted_locs = sorted(union.keys(), key=order_key)
url_xml = []
for loc in sorted_locs:
    lm = union.get(loc) or "2026-12-03T04:12:00+00:00"
    url_xml.append("\t<url>\n\t\t<loc>%s</loc>\n\t\t<lastmod>%s</lastmod>\n\t\t<changefreq>weekly</changefreq>\n\t</url>\n" % (loc, lm))
sitemap_xml = (
    '<?xml version="1.0" encoding="UTF-8"?>\n'
    '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "".join(url_xml)
    + "</urlset>\n"
)
open("sitemap.xml", "w", encoding="utf-8").write(sitemap_xml)
print("sitemap.xml rewritten: %d urls" % len(sorted_locs))

# --- download missing assets ---------------------------------------------
for url, rel in DOWNLOADS:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "mirror-fix/1.0 (+https://ipkorotkov.online)"})
        data = urllib.request.urlopen(req, timeout=60).read()
        os.makedirs(os.path.dirname(rel), exist_ok=True)
        with open(rel, "wb") as fh:
            fh.write(data)
        print("FETCHED %s (%d bytes)" % (rel, len(data)))
    except Exception as e:  # noqa: BLE001
        print("FETCH FAIL %s -> %s" % (url, e))

# --- regenerate missing WP image sizes (srcset variants) -----------------
try:
    from PIL import Image
except ImportError:
    Image = None
    for args in (["pillow"], ["--break-system-packages", "pillow"]):
        p = subprocess.run([sys.executable, "-m", "pip", "install", "--quiet"] + args,
                          