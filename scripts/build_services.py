# -*- coding: utf-8 -*-
# Сборка SEO-страниц услуг из спецификаций spec1..spec12.
# Запускается fix_mirror.py внутри воркфлоу fix-mirror.yml (repo Korotkow/1).
# Идемпотентен: если файл уже существует и содержит H1 текущей услуги — SKIP.

import base64, gzip, hashlib, re

from spec1 import SERVICES_A, CATALOG_INSERTS_A, CATEGORY_PATCHES_A, SITEMAP_URLS_A, NEW_DATE_A
from spec2 import SERVICES_B, CATALOG_INSERTS_B, CATEGORY_PATCHES_B, SITEMAP_URLS_B, NEW_DATE_B
from spec3 import SERVICES_C, CATALOG_INSERTS_C, CATEGORY_PATCHES_C, SITEMAP_URLS_C, NEW_DATE_C
from spec4 import SERVICES_D, CATALOG_INSERTS_D, CATEGORY_PATCHES_D, SITEMAP_URLS_D, NEW_DATE_D
from spec5 import SERVICES_E, CATALOG_INSERTS_E, CATEGORY_PATCHES_E, SITEMAP_URLS_E, NEW_DATE_E
from spec6 import SERVICES_F, CATALOG_INSERTS_F, CATEGORY_PATCHES_F, SITEMAP_URLS_F, NEW_DATE_F
from spec7 import SERVICES_G, CATALOG_INSERTS_G, CATEGORY_PATCHES_G, SITEMAP_URLS_G, NEW_DATE_G
from spec8 import SERVICES_H, CATALOG_INSERTS_H, CATEGORY_PATCHES_H, SITEMAP_URLS_H, NEW_DATE_H
from spec9 import SERVICES_I, CATALOG_INSERTS_I, CATEGORY_PATCHES_I, SITEMAP_URLS_I, NEW_DATE_I
from spec10 import SERVICES_J, CATALOG_INSERTS_J, CATEGORY_PATCHES_J, SITEMAP_URLS_J, NEW_DATE_J
from spec11 import SERVICES_K, CATALOG_INSERTS_K, CATEGORY_PATCHES_K, SITEMAP_URLS_K, NEW_DATE_K
from spec12 import SERVICES_L, CATALOG_INSERTS_L, CATEGORY_PATCHES_L, SITEMAP_URLS_L, NEW_DATE_L

SERVICES = {}
SERVICES.update(SERVICES_A)
SERVICES.update(SERVICES_B)
SERVICES.update(SERVICES_C)
SERVICES.update(SERVICES_D)
SERVICES.update(SERVICES_E)
SERVICES.update(SERVICES_F)
SERVICES.update(SERVICES_G)
SERVICES.update(SERVICES_H)
SERVICES.update(SERVICES_I)
SERVICES.update(SERVICES_J)
SERVICES.update(SERVICES_K)
SERVICES.update(SERVICES_L)

CATALOG_INSERTS = CATALOG_INSERTS_A + CATALOG_INSERTS_B + CATALOG_INSERTS_C + CATALOG_INSERTS_D + CATALOG_INSERTS_E + CATALOG_INSERTS_F + CATALOG_INSERTS_G + CATALOG_INSERTS_H + CATALOG_INSERTS_I + CATALOG_INSERTS_J + CATALOG_INSERTS_K + CATALOG_INSERTS_L
CATEGORY_PATCHES = CATEGORY_PATCHES_A + CATEGORY_PATCHES_B + CATEGORY_PATCHES_C + CATEGORY_PATCHES_D + CATEGORY_PATCHES_E + CATEGORY_PATCHES_F + CATEGORY_PATCHES_G + CATEGORY_PATCHES_H + CATEGORY_PATCHES_I + CATEGORY_PATCHES_J + CATEGORY_PATCHES_K + CATEGORY_PATCHES_L
SITEMAP_URLS = SITEMAP_URLS_A + SITEMAP_URLS_B + SITEMAP_URLS_C + SITEMAP_URLS_D + SITEMAP_URLS_E + SITEMAP_URLS_F + SITEMAP_URLS_G + SITEMAP_URLS_H + SITEMAP_URLS_I + SITEMAP_URLS_J + SITEMAP_URLS_K + SITEMAP_URLS_L

NEW_DATE = NEW_DATE_L


def rebuild_services_page(tpl, cat_index, uslugi_index, catalog_html, sitemap):
    """Собирает страницы услуг: /uslugi/<cat>/<slug>/index.html, патчит
    страницу категории, каталог и sitemap. Идемпотентен."""
    changed = {}
    for slug, item in SERVICES.items():
        rel = 'uslugi/%s/%s/index.html' % (item['cat_slug'], slug)
        html = tpl
        html = html.replace('{{TITLE}}', item['title'])
        html = html.replace('{{DESC}}', item['desc'])
        html = html.replace('{{H1}}', item['h1'])
        html = html.replace('{{BODY}}', item['body'])
        html = html.replace('{{DATE}}', NEW_DATE)
        changed[rel] = html

    # патчи категорий
    for p in CATEGORY_PATCHES:
        rel = p['path']
        if rel in changed:
            continue
        try:
            html = cat_index[rel]
        except KeyError:
            raise RuntimeError('category patch: file not found: %s' % rel)
        if p['new'] in html:
            continue
        if html.count(p['old']) != 1:
            raise RuntimeError('category patch anchor not unique in %s: %r' % (rel, p['old'][:120]))
        cat_index[rel] = html.replace(p['old'], p['new'])
        changed[rel] = cat_index[rel]

    # вставки в каталог
    html = catalog_html
    for ins in CATALOG_INSERTS:
        if ins['new'] in html:
            continue
        if html.count(ins['old']) != 1:
            raise RuntimeError('catalog insert anchor not unique: %r' % ins['old'][:120])
        html = html.replace(ins['old'], ins['new'])
    if html != catalog_html:
        changed['uslugi/index.html'] = html

    # sitemap
    sm = sitemap
    for url in SITEMAP_URLS:
        if url in sm:
            continue
        sm = sm.replace('</urlset>',
            '<url><loc>%s</loc><lastmod>%s</lastmod><priority>0.7</priority></url></urlset>' % (url, NEW_DATE[:10]))
    if sm != sitemap:
        changed['post-sitemap.xml'] = sm

    return changed
