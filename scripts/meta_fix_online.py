#!/usr/bin/env python3
"""Add missing <meta name="description"> to key pages (idempotent).

Executed by the fix-mirror workflow via scripts/portfolio_cards.py;
cwd is the gh-pages checkout of the published site.

Fallback order: og:description of the page (synced to ~160 chars) ->
static text from META_DESCRIPTIONS. Skips pages that already carry
<meta name="description"> in any quoting style.
"""
import os
import re

META_DESCRIPTIONS = {
    "kartochki-tovarov-dlya-marketpleysov/index.html":
        "Как создать карточку товара для Wildberries, Ozon и Яндекс Маркета: "
        "главное фото, инфографика, дополнительные изображения, нейросети и проверка требований площадок.",
    "portfolio/index.html":
        "Портфолио работ: сайты и интернет-магазины, программы и интерфейсы, "
        "дизайн и иллюстрации. Реальные проекты Константина Короткова.",
}


def _og_description(html):
    m = (re.search(r'property=["\']og:description["\'][^>]+content=["\']([^"\']+)', html, re.I)
         or re.search(r'content=["\']([^"\']+)["\'][^>]+property=["\']og:description["\']', html, re.I))
    return m.group(1).strip() if m else None


def _shorten(text, limit=165):
    if len(text) <= limit:
        return text
    cut = text[:limit].rsplit(" ", 1)[0].rstrip(",.!")
    return cut + "…"


def _add_meta_description(path):
    if not os.path.isfile(path):
        print("META FIX: missing %s" % path)
        return
    with open(path, encoding="utf-8", errors="replace") as fh:
        html = fh.read()
    if re.search(r'<meta[^>]+name=["\']description["\']', html, re.I):
        print("META FIX: %s already has description" % path)
        return
    m = re.search(r"(<title[^>]*>.*?</title>)", html, re.S | re.I)
    if not m:
        print("META FIX: no <title> in %s" % path)
        return
    text = _og_description(html) or META_DESCRIPTIONS.get(path)
    if not text:
        print("META FIX: no source text for %s" % path)
        return
    meta = '\n\t<meta name="description" content="%s" />' % _shorten(text).replace('"', "&quot;")
    html = html.replace(m.group(1), m.group(1) + meta, 1)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(html)
    print("META FIX: description added to %s" % path)


for _rel in sorted(set(META_DESCRIPTIONS)):
    _add_meta_description(_rel)
print("meta fix done")
