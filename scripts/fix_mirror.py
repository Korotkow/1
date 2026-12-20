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
11. Repairs an escaped literal "\\n" (backslash + n) that 114 of the scraped
    pages carry between the closing Yandex.Metrika comment and </head>.
    A text node in <head> makes the browser switch into body early, so the
    characters "\\n" are rendered as visible text above the header.
    Only that exact pattern is touched; "\\n" inside <code> listings of posts
    is legit source code and must not be modified.
12. WP detox (18.12): strips the remaining WordPress-only machinery from
    every page — dead comment forms (wp-comments-post.php), the Jetpack form
    shell on /contacts/ (keeps the modern FormSubmit form), the admin-ajax
    config script, wp-emoji loader, Contact Form 7 tags, WP/Site Kit
    generator metas, shortlink, Jetpack stats CSS and, when no page uses
    their classes, the Yandex Zen widget CSS links; deletes the orphaned
    plugin files from gh-pages.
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
# Replace the form with a direct-contacts note (same data as the contacts card).
CONTACT_NOTE = (
    '<section class="kc-card"><h2>Заявка</h2>'
    '<p class="kc-note">Форма отправки временно недоступна — напишите напрямую, отвечу быстро:</p>'
    '<div class="kc-item"><span class="kc-label">Telegram</span>'
    '<a href="https://t.me/+79641519362" target="_blank" rel="noopener noreferrer">Написать в Telegram</a></div>'
    '<div class="kc-item"><span class="kc-label">Электронная почта</span>'
    '<a href="mailto:tochka_rosta24@list.ru">tochka_rosta24@list.ru</a></div>'
    '<div class="kc-item"><span class="kc-label">MAX</span>'
    '<a href="https://max.ru/u/f9LHodD0cOLDCVk4BwdKehW1RsW5hzz6v6N22YWoCYZJZyfWY8FRM7XEB7U" target="_blank" rel="noopener noreferrer">Написать в MAX</a></div>'
    '</section>'
)
RE_JP_FORM = re.compile(
    r"<form\b[^>]*jetpack-contact-form__form[^>]*>.*?</form>\s*", re.I | re.S
)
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
# Kostya 20.12: the site title in the header (and the footer copy, og:site_name
# and the Yoast WebSite schema name) must read "Услуги программиста удалённо".
# Matches only where the phrase is directly followed by "<" or a quote (tag /
# attribute / JSON boundaries), so body-text mentions are never touched.
# The lookahead keeps the replacement idempotent across re-runs.
RE_SITE_TITLE = re.compile(r"Услуги программиста(?=<|\\?\")")
RE_JP_STATS_BARE = re.compile(
    r"[ \t]*_stq = window\._stq \|\| \[\];.*?//#\s*sourceURL=jetpack-stats-js-before[ \t\r\n]*",
    re.S,
)
# Escaped literal "\n" between the Metrika closing comment and </head>
# (see item 11 of the docstring). Exact-context pattern only.
RE_HEAD_LIT_NEWLINE = re.compile(
    r"(<!-- /Yandex\.Metrika counter -->)\\n+(</head>)"
)

# --- item 12: WP detox ------------------------------------------------------
# Static pages must carry no WordPress-only machinery: emoji loader,
# Contact Form 7 (backend-only), the dead Jetpack form shell, comment forms
# posting to wp-comments-post.php, and WP/Site Kit generator metas.
# Theme fonts, core interactivity JS (the menu), wp-content/uploads,
# inline theme styles, Metrika/GA and the AdSense metas are NOT touched.


def _div_end(s, start):
    """Index right after the </div> that closes the <div ...> at `start`."""
    depth = 0
    for m in re.finditer(r"<(/?)div\b[^>]*>", s[start:]):
        if m.group(1):
            depth -= 1
            if depth == 0:
                return start + m.end()
        else:
            depth += 1
    return -1


RE_JP_FORM_SHELL = re.compile(r"<div[^>]*data-test=['\"]contact-form['\"][^>]*>")
RE_WP_COMMENTS_BLOCK = re.compile(r"<div[^>]*\bwp-block-comments(?:\s|['\"]),?[^>]*>")
RE_WP_GENERATOR = re.compile(
    r"<meta name=['\"]generator['\"] content=['\"](?:WordPress|Site Kit by Google)[^'\"]*['\"]\s*/?>\s*",
    re.I,
)
RE_SHORTLINK = re.compile(r"<link[^>]*rel=['\"]shortlink['\"][^>]*>\s*", re.I)
RE_RSS_FEED_LINK = re.compile(
    r"<link\b[^>]*\brel=['\"]alternate['\"][^>]*>\s*", re.I
)


def _is_rss_alternate(m):
    tag = m.group(0)
    if "application/rss+xml" not in tag and "application/atom+xml" not in tag:
        return False
    if "/feed/" not in tag:
        return False
    return True
RE_EMOJI_STYLE = re.compile(
    r"<style id=['\"]wp-emoji-styles-inline-css['\"][^>]*>.*?</style>\s*", re.I | re.S
)
RE_EMOJI_JSON = re.compile(
    r"<script id=['\"]wp-emoji-settings['\"][^>]*>.*?</script>\s*", re.I | re.S
)
RE_EMOJI_MODULE = re.compile(
    r"<script type=['\"]module['\"]>(?:(?!</script>).)*?wp-emoji-settings(?:(?!</script>).)*?</script>\s*",
    re.I | re.S,
)
RE_CF7_SCRIPT = re.compile(
    r"<script\b[^>]*\b(?:contact-form-7|swv-js)\b[^>]*>.*?</script>\s*", re.I | re.S
)
RE_CF7_LINK = re.compile(r"<link\b[^>]*\bcontact-form-7\b[^>]*>\s*", re.I)
RE_ADMIN_AJAX_CFG = re.compile(
    r"<script\b(?:(?!</script>).)*?['\"]admin_ajax_url['\"](?:(?!</script>).)*?</script>\s*",
    re.I | re.S,
)
RE_COMMENT_REPLY_JS = re.compile(
    r"<script\b[^>]*\bid=['\"]comment-reply-js['\"][^>]*></script>\s*", re.I
)
RE_JP_STYLE = re.compile(
    r"<style id=['\"]jetpack-[\w-]*-inline-css['\"][^>]*>.*?</style>\s*", re.I | re.S
)
RE_ZEN_CSS_LINK = re.compile(r"<link[^>]*widget-for-yandex-zen[^>]*>\s*", re.I)
RE_PROZEN_CSS_LINK = re.compile(r"<link[^>]*prozen-integration-for-dzen[^>]*>\s*", re.I)

DZEN_CLASSES = [
    "dzen-card", "dzen-image", "dzen-overlay", "dzen-logo", "dzen-text", "zenimage",
    "prozen-dzen-card", "prozen-dzen-block", "is-provider-prozen",
]


def _strip_jp_form_shell(s):
    """On /contacts/: unwrap the dead Jetpack form container and keep the
    modern <style>+<form id="order-form"> that install_contact_form.py
    injected INSIDE it. Idempotent: no shell -> no change."""
    m = RE_JP_FORM_SHELL.search(s)
    if not m:
        return s, 0
    end = _div_end(s, m.start())
    if end == -1:
        return s, 0
    block = s[m.start():end]
    inner = block[len(m.group(0)):-len("</div>")]
    istyle = inner.find("<style>")
    iform = inner.find("<form ")
    iend = inner.find("</form>")
    if istyle == -1 or iform == -1 or iend == -1 or iend < iform:
        return s, 0
    keep = inner[istyle:iend + len("</form>")]
    if "contact-form-modern" not in keep:
        return s, 0
    return s[:m.start()] + keep + s[end:], 1


def _strip_comments_block(s):
    """Remove the whole WP comments block (heading + comment form posting to
    the dead wp-comments-post.php). Balanced-div removal; post navigation
    living in the same wrapper div is NOT touched. Idempotent."""
    removed = 0
    for _ in range(3):
        m = RE_WP_COMMENTS_BLOCK.search(s)
        if not m:
            break
        end = _div_end(s, m.start())
        if end == -1:
            break
        s = s[:m.start()] + s[end:]
        removed += 1
    return s, removed


def wp_detox(s, keep_dzen_css):
    """Strip WP-only machinery from one page. Returns (s, counters)."""
    c = {"jp_shell": 0, "comments": 0, "cf7": 0, "emoji": 0, "meta": 0, "other": 0}
    s, c["jp_shell"] = _strip_jp_form_shell(s)
    s, c["comments"] = _strip_comments_block(s)
    s, n = RE_ADMIN_AJAX_CFG.subn("", s)
    c["other"] += n
    s, n = RE_EMOJI_STYLE.subn("", s)
    c["emoji"] += n
    s, n = RE_EMOJI_JSON.subn("", s)
    c["emoji"] += n
    s, n = RE_EMOJI_MODULE.subn("", s)
    c["emoji"] += n
    s, n = RE_CF7_SCRIPT.subn("", s)
    c["cf7"] += n
    s, n = RE_CF7_LINK.subn("", s)
    c["cf7"] += n
    s, n = RE_COMMENT_REPLY_JS.subn("", s)
    c["cf7"] += n
    s, n = RE_WP_GENERATOR.subn("", s)
    c["meta"] += n
    s, n = RE_SHORTLINK.subn("", s)
    c["meta"] += n
    s, n = RE_JP_STYLE.subn("", s)
    c["other"] += n
    if not keep_dzen_css:
        s, n = RE_ZEN_CSS_LINK.subn("", s)
        c["other"] += n
        s, n = RE_PROZEN_CSS_LINK.subn("", s)
        c["other"] += n
    s, n = RE_RSS_FEED_LINK.subn(lambda m: "" if _is_rss_alternate(m) else m.group(0), s)
    c["other"] += n
    return s, c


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
]

html_files = sorted(
    f for f in set(glob.glob("**/*.html", recursive=True))
    if not f.startswith("main-repo/") and os.path.isfile(f)
)

nav_stats = {}
detox_stats = {}
head_lit_fixed = 0
# WP detox: the Yandex Zen widget CSS files are removed from gh-pages only
# if NO page uses their classes (keep_dzen_css=True when usage is found).
keep_dzen_css = False
for _f in html_files:
    try:
        _t = open(_f, encoding="utf-8", errors="replace").read()
    except OSError:
        continue
    if any(
        re.search(r"class=['\"].*?\b" + re.escape(_c) + r"\b", _t)
        for _c in DZEN_CLASSES
    ):
        keep_dzen_css = True
        break
link_removed = 0
script_removed = 0
form_replaced = 0
jp_tag_removed = 0
title_patched = 0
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
    s, n5 = RE_JP_FORM.subn(CONTACT_NOTE, s)
    s, n6 = RE_JP_TAG.subn("", s)
    s, n7 = RE_JP_SCRIPT.subn("", s)
    s, n8 = RE_JP_STATS_BARE.subn("", s)
    s, dc = wp_detox(s, keep_dzen_css)
    for k, v in dc.items():
        if v:
            detox_stats[k] = detox_stats.get(k, 0) + v
    s, n_head_lit = RE_HEAD_LIT_NEWLINE.subn(r"\1\n\2", s)
    head_lit_fixed += n_head_lit
    form_replaced += n5
    jp_tag_removed += n6 + n7 + n8
    s, n_t = RE_SITE_TITLE.subn("Услуги программиста удалённо", s)
    title_patched += n_t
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
print("Jetpack forms replaced with contacts note: %d" % form_replaced)
print("Jetpack form tags removed: %d" % jp_tag_removed)
print("Site-title phrase patched: %d occurrences" % title_patched)
print("Escaped literal \\n before </head> repaired: %d" % head_lit_fixed)
print("WP detox — Jetpack form shells unwrapped: %d (comments blocks removed: %d)"
      % (detox_stats.get("jp_shell", 0), detox_stats.get("comments", 0)))
print("WP detox — CF7 tags: %d, emoji: %d, generator/shortlink metas: %d, other: %d"
      % (detox_stats.get("cf7", 0), detox_stats.get("emoji", 0),
         detox_stats.get("meta", 0), detox_stats.get("other", 0)))

# --- WP detox: delete orphaned plugin/theme files -------------------------
DETOX_DELETE = [
    "wp-content/plugins/contact-form-7/includes/css/styles.css",
    "wp-content/plugins/contact-form-7/includes/js/index.js",
    "wp-content/plugins/contact-form-7/includes/swv/js/index.js",
    "wp-includes/js/comment-reply.min.js",
    "wp-includes/js/wp-emoji-release.min.js",
    "author/admin/index.html",
]
if not keep_dzen_css:
    DETOX_DELETE += [
        "wp-content/plugins/widget-for-yandex-zen/css/widget-for-yandex-zen.css",
        "wp-content/plugins/prozen-integration-for-dzen/assets/dzen-cards.css",
    ]
for rel in DETOX_DELETE:
    if os.path.isfile(rel):
        os.remove(rel)
        print("DETOX DELETED %s" % rel)
    else:
        print("DETOX delete skip (missing): %s" % rel)
    d = os.path.dirname(rel)
    while d and d not in (".", "/", ""):
        try:
            os.rmdir(d)
        except OSError:
            break
        d = os.path.dirname(d)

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
    "avtomatizaciya-na-python": "programmirovanie-avtomatizaciya",
    "parser-cen": "parsing-obrabotka-dannyh",
    "dorabotki-i-lechenie-wordpress": "sozdanie-sajtov",
    "sozdanie-sajtov-pod-klyuch": "sozdanie-sajtov",
    "udalyonnoe-upravlenie-bpla": "programmirovanie-avtomatizaciya",
}
RE_MAIN_BLOCK = re.compile(r"<main\b.*?</main>", re.S)
RE_USLUG_REF = re.compile(r"/uslugi/([a-z0-9-]+)/")
CTA_RE = re.compile(
    r'<section style="margin-top:2rem;padding:1rem 1\.25rem;'
    r'border:1px solid #cfd8dc;border-radius:12px;">.*?</section>\s*', re.S
)


def _dedupe_cta(main_txt):
    """Keep only the first CTA block; return (text, removed_count)."""
    blocks = list(CTA_RE.finditer(main_txt))
    if len(blocks) <= 1:
        return main_txt, 0
    out = main_txt[:blocks[0].start()] + blocks[0].group(0)
    prev_end = blocks[0].end()
    for m in blocks[1:]:
        out += main_txt[prev_end:m.start()]
        prev_end = m.end()
    out += main_txt[prev_end:]
    return out, len(blocks) - 1

def uslug_match(slug):
    for pat, uslug_slug, title in USLUG_SERVICES:
        if re.search(pat, slug):
            return uslug_slug, title
    return USLUG_DEFAULT

cta_added = cta_skipped = 0
cta_deduped = 0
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
        # Service pages themselves never get the article CTA (svc_cta_fix
        # manages their blocks); skipping avoids add/remove ping-pong.
        if path.startswith("uslugi/"):
            continue
        with open(path, encoding="utf-8", errors="replace") as fh:
            s = fh.read()
        n_broken = 0
        for old_slug, target in BROKEN_USLUG_MAP.items():
            n_broken += s.count("/uslugi/%s/" % old_slug)
            s = s.replace("/uslugi/%s/" % old_slug, "/uslugi/%s/" % target)
        broken_fixed += n_broken
        m = RE_MAIN_BLOCK.search(s)
        n_dup_file = 0
        if m:
            main_txt, n_dup_file = _dedupe_cta(m.group(0))
            if n_dup_file:
                s = s[:m.start()] + main_txt + s[m.end():]
                m = RE_MAIN_BLOCK.search(s)
                cta_deduped += n_dup_file
                with open(path, "w", encoding="utf-8") as fh:
                    fh.write(s)
        if "Нужна помощь по теме статьи?" in (m.group(0) if m else ""):
            cta_skipped += 1
            continue
        ref_slugs = set(RE_USLUG_REF.findall(m.group(0))) if m else set()
        if not m or not (ref_slugs & USLUG_VALID):
            cta_skipped += 1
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
print("Posts CTA services blocks added: %d (skipped: %d)" % (cta_added, cta_skipped))
print("CTA blocks deduplicated: %d" % cta_deduped)
print("Broken /uslugi/ links redirected: %d" % broken_fixed)



# --- generate new service pages (one-shot) -------------------------------
# tools/build-services/build_services.py (in main) creates any new service
# pages from the existing page template, updates the /uslugi/ catalog links
# and post-sitemap.xml. Aborts before committing on any mismatch.
_r2 = subprocess.run(
    [sys.executable, os.path.join("main-repo", "tools", "build-services",
                                  "build_services.py"), "."],
    capture_output=True, text=True,
)
print(_r2.stdout)
if _r2.stderr:
    print(_r2.stderr)
if _r2.returncode != 0:
    print("BUILD SERVICES FAILED - aborting so the mirror is not committed broken")
    sys.exit(1)

# --- part 2 executed in the same globals (kept small for API pushes) ---
_p2 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fix_mirror_p2.py")
exec(compile(open(_p2, encoding="utf-8").read(), _p2, "exec"))
