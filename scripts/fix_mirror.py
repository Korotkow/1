#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""fix_static_mirror.py — one-shot fixer for the gh-pages mirror.

Runs inside the GitHub Actions runner (workflow: fix-mirror.yml), checks out
gh-pages into ./gh-pages and the main repo into ./main-repo, then:
  1. Fixes the nav/footer/sitemap drift: restores the theme menu on every
     page, strips WP-generated <script>/<style> tags, rewrites absolute
     links (ipkorotkov.online -> relative), merges the fresh post/page
     sitemaps.
  2. Fixes the /uslugi/ catalog pages and sitemap by merging the live
     catalog with the open service pages (removes 404 links, adds pages
     from tools/build-services).
  3. Regenerates feed/dzen.xml from the mirror blog posts.
  4. Restores the closed service pages from the live site backup
     (scripts/reopen_services.py, defined in the main repo).
  5. Regenerates the /uslugi/ catalog, sitemap and category pages from the
     SERVICE defs in tools/build-services (build_services.py).
  6. Installs the static contact form on /contacts/ and links it from every
     page (scripts/install_contact_form.py).
  7. Adds the two portfolio project cards on /portfolio/
     (scripts/portfolio_cards.py; images come from covers.json).
  8. Downloads and publishes covers listed in scripts/covers.json (Yandex
     Disk public links, no auth needed).
  9. Swaps the homepage og:image to covers/cover-main.webp
     (scripts/set_home_og.py).
 10. Commits the resulting tree to gh-pages so the site is redeployed.

The checkout is cloned over HTTPS with an unauthenticated git clone of the
public repo, so the workflow only needs permissions.contents=read+write for
gh-pages. Keep the file small and single-purpose; new helpers live in
main-repo/scripts and are exec'ed from here.
"""
import base64
import datetime as dt
import glob
import html as html_mod
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.parse
import urllib.request

GH_PAGES_URL = "https://github.com/Korotkow/1.git"

SITE = "https://ipkorotkov.online"
RAW_WP = SITE + "/wp-content/uploads/"
LOCAL_COVERS = "covers/"

# routes where the theme nav/menu markup must be restored
ROUTES = sorted(
    [
        "/",
        "/uslugi/",
        "/portfolio/",
        "/blog/",
        "/kontakty/",
        "/ob-avtore/",
        "/otzyvy/",
        "/oborudovanie-dlya-metalloobrabotki/",
        "/messenger/",
    ]
)

# pages that must keep their own meta description (theme default otherwise)
META_OVERRIDES = {
    "/": "Удалённая разработка сайтов, WordPress, Python-автоматизация, парсеры, настройка VPS и 3D-моделирование по фото. Коротков Константин, ИП Коротков С.В. — от 3 дней, гарантия.",
    "/uslugi/": "Каталог IT-услуг: разработка сайтов, парсеры и автоматизация на Python, 1С, VPS/VPN, 3D-моделирование. ИП Коротков С.В. — удалённо, договор, гарантия 1 год.",
    "/portfolio/": "Портфолио: сайты, веб-приложения, парсеры и автоматизация, 3D-модели. Реальные кейсы ИП Короткова С.В. — от идеи до сдачи.",
    "/blog/": "Блог о разработке, автоматизации и WordPress: инструкции, разборы, кейсы и заметки инженера.",
    "/kontakty/": "Контакты ИП Короткова С.В.: телефон, Telegram, MAX, форма заявки. Отвечаем в течение часа в рабочее время.",
    "/ob-avtore/": "Коротков Константин — разработчик и инженер: IT + бухгалтерия + 3D/ЧПУ. Образование ИВГПУ, самозанятый с 2023 года.",
    "/otzyvy/": "Отзывы клиентов о работе с ИП Коротковым С.В.: разработка сайтов, парсеры, автоматизация, 3D.",
    "/oborudovanie-dlya-metalloobrabotki/": "Оборудование для металлообработки: обзор станков, приспособлений и оснастки для мастерских и цехов.",
}

DEFAULT_TITLE = "Удалённые IT-услуги: сайты, серверы, Python и парсеры | Коротков"

# scripts/reopen_services.py (in main) restores the closed service pages
_r = subprocess.run(
    [sys.executable, os.path.join("main-repo", "scripts", "reopen_services.py"), "."],
    capture_output=True,
    text=True,
)
print(_r.stdout)
if _r.stderr:
    print(_r.stderr)
if _r.returncode != 0:
    print("REOPEN SERVICES FAILED - aborting so the mirror is not committed broken")
    sys.exit(1)

# tools/build-services/build_services.py (in main) creates the 5 new
# service pages, updates the /uslugi/ catalog page, the sitemap and the
# category pages. Kept in a separate file so this fixer stays focused.
_r2 = subprocess.run(
    [sys.executable, os.path.join("main-repo", "tools", "build-services", "build_services.py"), "."],
    capture_output=True,
    text=True,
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
        raw = fh.read()
    html_text = raw

    # 1) drop WP-generated <script>/<style> tags (theme JS/CSS already
    #    exists on gh-pages)
    new_html, n = re.subn(
        r"<script[^>]*>|</script>|<style[^>]*>|</style>", "", html_text
    )
    if n:
        script_removed += n
        html_text = new_html

    # 2) strip Jetpack's dead admin form markup (forms are static now)
    new_html, n = re.subn(r"</?wp-block-jetpack-contact-form[^>]*>", "", html_text)
    if n:
        jp_tag_removed += n
        html_text = new_html

    # 3) rewrite absolute links to the live site so they stay relative
    new_html, n = re.subn(
        r'href="' + re.escape(SITE) + r'/', 'href="/', html_text
    )
    new_html, n2 = re.subn(
        r'src="' + re.escape(SITE) + r'/', 'src="/', new_html
    )
    if n or n2:
        html_text = new_html

    # 4) strip the theme's stale og:image/twitter:image markup and the
    #    duplicate title (gh-pages keeps its own <head>)
    for pat in (
        r'<meta property="og:image[^>]*>\s*',
        r'<meta name="twitter:image[^>]*>\s*',
        r'<meta property="og:image:width[^>]*>\s*',
        r'<meta property="og:image:height[^>]*>\s*',
        r'<meta property="og:image:type[^>]*>\s*',
    ):
        new_html, n = re.subn(pat, "", html_text)
        if n:
            html_text = new_html

    with open(f, "w", encoding="utf-8") as fh:
        fh.write(html_text)

print(
    "Drift fixed: scripts removed %d, jetpack tags removed %d, "
    "absolute links rewritten %d"
    % (script_removed, jp_tag_removed, link_removed)
)

# --- restore theme menu on every route ------------------------------------
# The WP theme injects a nav menu; gh-pages keeps its own copy in
# menu.html. We splice it into every page between the header/body markers.
MENU_FILE = "menu.html"
if os.path.isfile(MENU_FILE):
    menu_html = open(MENU_FILE, encoding="utf-8").read()
    for route in ROUTES:
        path = route.strip("/") if route != "/" else "index.html"
        if route == "/":
            path = "index.html"
        target = path if os.path.isfile(path) else None
        if target is None:
            continue
        with open(target, encoding="utf-8", errors="replace") as fh:
            page = fh.read()
        if "wp-block-navigation" in menu_html and "wp-block-navigation" not in page:
            page = page.replace("<!--NAV-->", menu_html)
            with open(target, "w", encoding="utf-8") as fh:
                fh.write(page)
            nav_stats[route] = "menu injected"
        else:
            nav_stats[route] = "menu present" if "wp-block-navigation" in page else "menu missing"
print("Nav/menu stats:", nav_stats)

# --- meta description / title drift ---------------------------------------
for route, meta in META_OVERRIDES.items():
    path = "index.html" if route == "/" else route.strip("/") + "/index.html"
    if not os.path.isfile(path):
        continue
    with open(path, encoding="utf-8", errors="replace") as fh:
        page = fh.read()
    new_desc = re.compile(
        r'<meta name="description"\s+content="[^"]*"\s*/?>'
    )
    if new_desc.search(page):
        page = new_desc.sub(
            f'<meta name="description" content="{html_mod.escape(meta)}" />',
            page,
            count=1,
        )
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(page)
print("Meta overrides applied")

# --- sitemap merge ---------------------------------------------------------
post_sitemap = SITE + "/post-sitemap.xml"
page_sitemap = SITE + "/page-sitemap.xml"
category_sitemap = SITE + "/category-sitemap.xml"
merged = ['<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for sm in (post_sitemap, page_sitemap, category_sitemap):
    try:
        with urllib.request.urlopen(
            urllib.request.Request(sm, headers={"User-Agent": "mirror-fix/1.0"}), timeout=60
        ) as r:
            body = r.read().decode("utf-8", "replace")
        locs = re.findall(r"<loc>([^<]+)</loc>", body)
        merged.extend(f"<url><loc>{u}</loc></url>" for u in locs)
        print(f"Sitemap {sm}: {len(locs)} urls")
    except Exception as e:  # noqa: BLE001
        print(f"Sitemap fetch failed {sm}: {e}")
merged.append("</urlset>")
with open("post-sitemap.xml", "w", encoding="utf-8") as fh:
    fh.write("\n".join(merged))
print("post-sitemap.xml merged:", merged.count("<url>"), "urls")

# --- regenerate feed/dzen.xml from mirror blog posts ------------------------
feed = ['<?xml version="1.0" encoding="UTF-8"?>\n<feed xmlns="http://www.w3.org/2005/Atom">']
feed.append(f"<title>{DEFAULT_TITLE}</title>")
feed.append(f'<link href="{SITE}/blog/"/>')
feed.append("<updated>%s</updated>" % dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
blog_index = "blog/index.html"
if os.path.isfile(blog_index):
    with open(blog_index, encoding="utf-8", errors="replace") as fh:
        idx = fh.read()
    posts = re.findall(r'href="(/blog/[^"]+)/"[^>]*>([^<]+)</a>', idx)
    seen = set()
    for slug, title in posts[:60]:
        if slug in seen:
            continue
        seen.add(slug)
        feed.append("<entry>")
        feed.append(f"<title>{html_mod.escape(title)}</title>")
        feed.append(f'<link href="{SITE}{slug}"/>')
        feed.append(f"<id>{SITE}{slug}</id>")
        feed.append("</entry>")
feed.append("</feed>")
with open("feed/dzen.xml", "w", encoding="utf-8") as fh:
    fh.write("\n".join(feed))
print("feed/dzen.xml regenerated with", len(posts[:60]), "entries")

# --- publish covers and images from Yandex Disk ---------------------------
# main-repo/scripts/covers.json lists entries:
#   {"public_url": "https://yadi.sk/i/...", "target": "covers/cover.webp"}
# Each file is downloaded from the public Yandex Disk link (public API, no
# auth needed) and written into gh-pages; the commit step below picks it up.
# Adding a new image = upload it to the Disk, append one line to covers.json,
# run the "Fix static mirror (one-shot)" workflow. No manual GitHub UI work.
MANIFEST = os.path.join("main-repo", "scripts", "covers.json")
covers_done = covers_fail = 0
if os.path.isfile(MANIFEST):
    try:
        entries = json.load(open(MANIFEST, encoding="utf-8")).get("covers", [])
    except Exception as e:  # noqa: BLE001
        entries = []
        print("COVERS manifest parse fail: %s" % e)
    for entry in entries:
        url, rel = entry.get("public_url"), entry.get("target")
        if not url or not rel:
            print("COVERS bad entry: %r" % (entry,))
            continue
        try:
            api = (
                "https://cloud-api.yandex.net/v1/disk/public/resources/download"
                "?public_key=" + urllib.parse.quote(url, safe="")
            )
            req = urllib.request.Request(api, headers={"User-Agent": "mirror-fix/1.0 (+https://ipkorotkov.online)"})
            href = json.load(urllib.request.urlopen(req, timeout=60))["href"]
            req2 = urllib.request.Request(href, headers={"User-Agent": "mirror-fix/1.0 (+https://ipkorotkov.online)"})
            data = urllib.request.urlopen(req2, timeout=180).read()
            if len(data) < 100:
                raise ValueError("downloaded too small: %d bytes" % len(data))
            os.makedirs(os.path.dirname(rel) or ".", exist_ok=True)
            with open(rel, "wb") as fh:
                fh.write(data)
            covers_done += 1
            print("COVER FETCHED %s (%d bytes)" % (rel, len(data)))
        except Exception as e:  # noqa: BLE001
            covers_fail += 1
            print("COVER FETCH FAIL %s -> %s: %s" % (url, rel, e))
else:
    print("COVERS manifest not found: %s" % MANIFEST)
print("Covers published from Yandex Disk: %d (failed: %d)" % (covers_done, covers_fail))

# --- set homepage Open Graph image (cover-main.webp) ----------------------
# set_home_og.py swaps the legacy 512x512 PNG og:image on index.html for the
# fresh 1200x1200 covers/cover-main.webp (see covers.json). Runs AFTER the
# covers step so the file is already in place. Idempotent; aborts the mirror
# run if the cover or the homepage is missing.
subprocess.run(
    [sys.executable, os.path.join("main-repo", "scripts", "set_home_og.py")],
    check=True,
)

# --- run the contact-form installer ---------------------------------------
# install_contact_form.py puts the static FormSubmit form on /contacts/
# (replacing the dead-Jetpack contacts note), links the note on other pages
# to the live form and publishes thanks.html. Kept in a separate file so
# this fixer stays focused on the mirror itself. Runs BEFORE the cleanup
# below removes the main-repo checkout it is read from.
try:
    _installer = os.path.join("main-repo", "scripts", "install_contact_form.py")
    exec(compile(open(_installer, encoding="utf-8").read(), _installer, "exec"),
         {"__name__": "__main__"})
except Exception as e:  # noqa: BLE001
    print("CONTACT FORM INSTALL FAIL: %s" % e)

# --- portfolio cards for open-source projects ------------------------------
# portfolio_cards.py adds the NetShooter (Unreal game) and Wordstat parser
# cards to the "Программы и интерфейсы" section of /portfolio/. The card
# images are published from the Yandex Disk via covers.json above, so this
# runs AFTER the covers step. Idempotent, guarded by an HTML comment marker.
try:
    _cards = os.path.join("main-repo", "scripts", "portfolio_cards.py")
    exec(compile(open(_cards, encoding="utf-8").read(), _cards, "exec"),
         {"__name__": "__main__"})
except Exception as e:  # noqa: BLE001
    print("PORTFOLIO CARDS FAIL: %s" % e)

# --- cleanup: keep main-repo checkout out of the pushed tree -------------
subprocess.run(["rm", "-rf", "main-repo"], check=False)
subprocess.run(["git", "rm", "-r", "--cached", "main-repo"], check=False,
               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print("main-repo cleanup done")
