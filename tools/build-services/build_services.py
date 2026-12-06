# -*- coding: utf-8 -*-
"""Собирает 5 новых страниц услуг из шаблона и обновляет каталог и sitemap.
Запускается из checkout ветки gh-pages (ROOT = текущая рабочая директория)."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = os.getcwd()

from spec1 import SERVICES_A, NEW_DATE
from spec2 import SERVICES_B, CATALOG_INSERTS, SITEMAP_URLS

SERVICES = {}
SERVICES.update(SERVICES_A)
SERVICES.update(SERVICES_B)

BS = chr(92)  # обратный слеш, чтобы не путать экранирование в исходнике


def rep(text, old, new, n=None):
    c = text.count(old)
    if n is not None and c != n:
        raise SystemExit('FAIL count: %r -> %d (expected %d)' % (old[:70], c, n))
    return text.replace(old, new)


TPL = os.path.join(ROOT, 'uslugi', 'sozdanie-sajtov', 'tehnicheskaya-seo-nastrojka', 'index.html')
src = open(TPL, encoding='utf-8').read()

OLD_PATH_PLAIN = 'sozdanie-sajtov/tehnicheskaya-seo-nastrojka'
OLD_PATH_ESC = 'sozdanie-sajtov' + BS + '/' + 'tehnicheskaya-seo-nastrojka'

for slug, sp in SERVICES.items():
    cat, cat_name = sp['cat_slug'], sp['cat_name']
    s = src
    s = rep(s, OLD_PATH_PLAIN, cat + '/' + slug, 2)
    s = rep(s, OLD_PATH_ESC, cat + BS + '/' + slug, 5)
    s = rep(s, '"name":"Создание сайтов и WordPress"', '"name":"' + cat_name + '"', 1)
    old_item = ('"item":"https:' + BS + '/' + BS + '/' + 'ipkorotkov.online' + BS + '/'
                + 'uslugi' + BS + '/' + 'sozdanie-sajtov' + BS + '/' + '"')
    new_item = ('"item":"https:' + BS + '/' + BS + '/' + 'ipkorotkov.online' + BS + '/'
                + 'uslugi' + BS + '/' + cat + BS + '/' + '"')
    s = rep(s, old_item, new_item, 1)
    s = rep(s, '2026-11-24T22:12:52+00:00', NEW_DATE, 1)
    s = rep(s, '2026-11-29T13:09:49+00:00', NEW_DATE, 2)
    s = rep(s, 'Базовая техническая SEO-настройка WordPress | Коротков', sp['title'], 3)
    s = rep(s, 'Базовая проверка WordPress: robots.txt, sitemap, Title, Description, canonical, robots и внутренние ссылки. Без обещаний позиций и массовой индексации.', sp['desc'], 3)
    s = rep(s, 'Техническая SEO-настройка сайта и подготовка к индексации', sp['h1'], 2)
    start = '<div class="entry-content alignfull wp-block-post-content has-global-padding is-layout-constrained wp-block-post-content-is-layout-constrained">' + chr(10)
    end = chr(10) + '</div>' + chr(10) + chr(9) + '</div>' + chr(10) + chr(9) + chr(10) + '</main>'
    i = s.index(start) + len(start)
    j = s.index(end, i)
    s = s[:i] + sp['body'] + s[j:]
    out_dir = os.path.join(ROOT, 'uslugi', cat, slug)
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, 'index.html'), 'w', encoding='utf-8') as f:
        f.write(s)
    print('OK page:', cat + '/' + slug)

CATALOG = os.path.join(ROOT, 'uslugi', 'index.html')
c = open(CATALOG, encoding='utf-8').read()
for ins in CATALOG_INSERTS:
    if c.count(ins['old']) != 1:
        raise SystemExit('CATALOG FAIL: %r count=%d' % (ins['old'][:60], c.count(ins['old'])))
    c = c.replace(ins['old'], ins['new'])
with open(CATALOG, 'w', encoding='utf-8') as f:
    f.write(c)
print('OK catalog')

SM = os.path.join(ROOT, 'post-sitemap.xml')
sm = open(SM, encoding='utf-8').read()
block = ''
for u in SITEMAP_URLS:
    if u in sm:
        raise SystemExit('SITEMAP FAIL: %s already present' % u)
    block += chr(10) + chr(9) + '<url>' + chr(10) + chr(9) * 2 + '<loc>' + u + '</loc>' + chr(10) + chr(9) * 2 + '<lastmod>' + NEW_DATE + '</lastmod>' + chr(10) + chr(9) + '</url>' + chr(10)
idx = sm.find('</urlset>')
sm = sm[:idx] + block + sm[idx:]
with open(SM, 'w', encoding='utf-8') as f:
    f.write(sm)
print('OK sitemap, total urls:', sm.count('<url>'))
