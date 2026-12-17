#!/usr/bin/env python3
"""Add missing <meta name="description"> to key pages (idempotent).

Executed by the fix-mirror workflow via scripts/portfolio_cards.py;
cwd is the gh-pages checkout of the published site.
"""
import os
import re

META_DESCRIPTIONS = {
    "kartochki-tovarov-dlya-marketpleysov/index.html":
        "Как создать карточку товара для Wildberries, Ozon и Яндекс Маркета: "
        "главное фото, инфографика, дополнительные изображения и требования площадок.",
    "portfolio/index.html":
        "Портфолио работ: сайты и интернет-магазины, программы и интерфейсы, "
        "дизайн и иллюстрации. Реальные проекты Константина Короткова.",
}


def _add_meta_description(path, text):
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
    meta = '\n\t<meta name="description" content="%s" />' % text.replace('"', "&quot;")
    html = html.replace(m.group(1), m.group(1) + meta, 1)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(html)
    print("META FIX: description added to %s" % path)


for _rel, _desc in META_DESCRIPTIONS.items():
    _add_meta_description(_rel, _desc)
print("meta fix done")
