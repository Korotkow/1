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
