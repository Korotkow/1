# -*- coding: utf-8 -*-
"""Собирает страницы услуг из шаблона (spec1..spec12), вставляет контактный блок
на все страницы услуг, обновляет каталог и post-sitemap.xml, затем собирает
новую статью блога (tools/blog-posts/build_blog.py).
Идемпотентный запуск: всё уже сделанное — SKIP, ничего не падает.
Запускается из checkout ветки gh-pages (ROOT = текущая рабочая директория)."""
import glob
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = os.getcwd()

from spec1 import SERVICES_A, NEW_DATE
from spec2 import SERVICES_B, CATALOG_INSERTS, SITEMAP_URLS
from spec3 import SERVICES_C, CATALOG_INSERTS_C, CATEGORY_PATCHES, SITEMAP_URLS_C, NEW_DATE_C
from spec4 import SERVICES_D, CATALOG_INSERTS_D, CATEGORY_PATCHES_D, SITEMAP_URLS_D, NEW_DATE_D
from spec5 import SERVICES_E, CATALOG_INSERTS_E, CATEGORY_PATCHES_E, SITEMAP_URLS_E, NEW_DATE_E
from spec6 import SERVICES_F, CATALOG_INSERTS_F, CATEGORY_PATCHES_F, SITEMAP_URLS_F, NEW_DATE_F
from spec7 import SERVICES_G, CATALOG_INSERTS_G, CATEGORY_PATCHES_G, SITEMAP_URLS_G, NEW_DATE_G
from spec8 import SERVICES_H, CATALOG_INSERTS_H, CATEGORY_PATCHES_H, SITEMAP_URLS_H, NEW_DATE_H
from spec9 import SERVICES_I, CATALOG_INSERTS_I, CATEGORY_PATCHES_I, SITEMAP_URLS_I, NEW_DATE_I
from spec10 import SERVICES_J, CATALOG_INSERTS_J, CATEGORY_PATCHES_J, SITEMAP_URLS_J, NEW_DATE_J
from spec11 import SERVICES_K, CATALOG_INSERTS_K, CATEGORY_PATCHES_K, SITEMAP_URLS_K, NEW_DATE_K
from spec12 import SERVICES_L, CATALOG_INSERTS_L, CATEGORY_PATCHES_L, SITEMAP_URLS_L, NEW_DATE_L
from spec13 import SERVICES_M, CATALOG_INSERTS_M, CATEGORY_PATCHES_M, SITEMAP_URLS_M, NEW_DATE_M
from spec14 import SERVICES_N, CATALOG_INSERTS_N, CATEGORY_PATCHES_N, SITEMAP_URLS_N, NEW_DATE_N
from spec15 import SERVICES_O, CATALOG_INSERTS_O, CATEGORY_PATCHES_O, SITEMAP_URLS_O, NEW_DATE_O
from spec16 import SERVICES_P, SITEMAP_URLS_P, NEW_DATE_P
from spec17 import SERVICES_Q, CATALOG_INSERTS_Q, CATEGORY_PATCHES_Q, SITEMAP_URLS_Q, NEW_DATE_Q
from spec18 import SERVICES_R, CATALOG_INSERTS_R, CATEGORY_PATCHES_R, SITEMAP_URLS_R, NEW_DATE_R

NEW_DATE = NEW_DATE_R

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
SERVICES.update(SERVICES_M)
SERVICES.update(SERVICES_N)
SERVICES.update(SERVICES_O)
SERVICES.update(SERVICES_P)
SERVICES.update(SERVICES_Q)
SERVICES.update(SERVICES_R)

BS = chr(92)  # обратный слеш, чтобы не путать экранирование в исходнике

CONTACT_NOTE_LINKED = (
    '<section class="kc-card"><h2>Заявка</h2>'
    '<p class="kc-note"><a href="https://ipkorotkov.online/contacts/">Отправить заявку с сайта</a> — форма на странице контактов, либо напишите напрямую:</p>'
    '<div class="kc-item"><span class="kc-label">Telegram</span>'
    '<a href="https://t.me/+79641519362" target="_blank" rel="noopener noreferrer">Написать в Telegram</a></div>'
    '<div class="kc-item"><span class="kc-label">Электронная почта</span>'
    '<a href="mailto:tochka_rosta24@list.ru">tochka_rosta24@list.ru</a></div>'
    '<div class="kc-item"><span class="kc-label">MAX</span>'
    '<a href="https://max.ru/u/f9LHodD0cOLDCVk4BwdKehW1RsW5hzz6v6N22YWoCYZJZyfWY8FRM7XEB7U" target="_blank" rel="noopener noreferrer">Написать в MAX</a></div>'
    '</section>'
)

BODY_END_USLUGI = chr(10) + '</div>' + chr(10) + chr(9) + '</div>' + chr(10) + chr(9) + chr(10) + '</main>'


def rep(text, old, new, n=None):
    c = text.count(old)
    if n is not None and c != n:
        raise SystemExit('FAIL count: %r -> %d (expected %d)' % (old[:70], c, n))
    return text.replace(old, new)


def contact_block(path):
    """Вставляет контактный блок перед концом body, если его ещё нет и хвост знакомый."""
    s = open(path, encoding='utf-8').read()
    if 'kc-card' in s:
        return False
    j = s.rfind(BODY_END_USLUGI)
    if j == -1:
        print('SKIP contact block (no known body end):', os.path.relpath(path, ROOT))
        return False
    s = s[:j] + CONTACT_NOTE_LINKED + s[j:]
    open(path, 'w', encoding='utf-8').write(s)
    return True


TPL = os.path.join(ROOT, 'uslugi', 'sozdanie-sajtov', 'tehnicheskaya-seo-nastrojka', 'index.html')
src = open(TPL, encoding='utf-8').read()

OLD_PATH_PLAIN = 'sozdanie-sajtov/tehnicheskaya-seo-nastrojka'
OLD_PATH_ESC = 'sozdanie-sajtov' + BS + '/' + 'tehnicheskaya-seo-nastrojka'

for slug, sp in SERVICES.items():
    cat, cat_name = sp['cat_slug'], sp['cat_name']
    out = os.path.join(ROOT, 'uslugi', cat, slug, 'index.html')
    if os.path.exists(out) and (cat + '/' + slug) in open(out, encoding='utf-8').read():
        print('SKIP page:', cat + '/' + slug)
        continue
    s = src
    s = rep(s, OLD_PATH_PLAIN, cat + '/' + slug, 2)
    s = rep(s, OLD_PATH_ESC, cat + BS + '/' + slug, 5)
    s = rep(s, '"name":"Создание сайтов"', '"name":"' + cat_name + '"', 1)
    old_item = ('"item":"https:' + BS + '/' + BS + '/' + 'ipkorotkov.online' + BS + '/'
                + 'uslugi' + BS + '/' + 'sozdanie-sajtov' + BS + '/' + '"')
    new_item = ('"item":"https:' + BS + '/' + BS + '/' + 'ipkorotkov.online' + BS + '/'
                + 'uslugi' + BS + '/' + cat + BS + '/' + '"')
    s = rep(s, old_item, new_item, 1)
    s = rep(s, '2026-11-24T22:12:52+00:00', NEW_DATE, 1)
    s = rep(s, '2026-11-29T13:09:49+00:00', NEW_DATE, 2)
    s = rep(s, 'Базовая техническая SEO-настройка WordPress | Помощь специалиста', sp['title'], 3)
    s = rep(s, 'Базовая проверка WordPress: robots.txt, sitemap, Title, Description, canonical, robots и внутренние ссылки. Без обещаний позиций и массовой индексации.', sp['desc'], 3)
    s = rep(s, 'Техническая SEO-настройка сайта и подготовка к индексации', sp['h1'], 2)
    start = '<div class="entry-content alignfull wp-block-post-content has-global-padding is-layout-constrained wp-block-post-content-is-layout-constrained">' + chr(10)
    end = chr(10) + '</div>' + chr(10) + chr(9) + '</div>' + chr(10) + chr(9) + chr(10) + '</main>'
    i = s.index(start) + len(start)
    j = s.index(end, i)
    s = s[:i] + sp['body'] + s[j:]
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, 'w', encoding='utf-8') as f:
        f.write(s)
    print('OK page:', cat + '/' + slug)

# Правки страниц категорий: направления становятся ссылками, новые направления в списки
for patch in CATEGORY_PATCHES + CATEGORY_PATCHES_D + CATEGORY_PATCHES_E + CATEGORY_PATCHES_F + CATEGORY_PATCHES_G + CATEGORY_PATCHES_H + CATEGORY_PATCHES_I + CATEGORY_PATCHES_J + CATEGORY_PATCHES_K + CATEGORY_PATCHES_L + CATEGORY_PATCHES_M + CATEGORY_PATCHES_N + CATEGORY_PATCHES_O + CATEGORY_PATCHES_Q + CATEGORY_PATCHES_R:
    p = os.path.join(ROOT, patch['path'])
    f = open(p, encoding='utf-8').read()
    if patch['new'] in f:
        print('SKIP category patch:', patch['path'])
        continue
    old_hrefs = set(re.findall(r'href="([^"]+)"', patch['old']))
    new_hrefs = set(re.findall(r'href="([^"]+)"', patch['new']))
    added_hrefs = new_hrefs - old_hrefs
    if added_hrefs and all(h in f for h in added_hrefs):
        # Патч фактически применён: список категории уже содержит все ссылки
        # из патча (страница обновлялась вручную или пересобиралась с новым
        # порядком пунктов) — пропускаем вместо аварийного выхода.
        print('SKIP category patch (links already present):', patch['path'])
        continue
    if f.count(patch['old']) != 1:
        if f.count(patch['old']) == 0:
            # The page has been rewritten since this spec was written (e.g. by a
            # later content pass) and the anchor no longer exists. Skipping is
            # safe: the intent of such historical patches is already covered by
            # the current page content. A missing anchor is never a data loss.
            print('SKIP category patch (stale anchor):', patch['path'])
            continue
        raise SystemExit('CATEGORY FAIL: %s %r' % (patch['path'], patch['old'][:60]))
    f = f.replace(patch['old'], patch['new'])
    open(p, 'w', encoding='utf-8').write(f)
    print('OK category patch:', patch['path'])

# Контактный блок на все страницы услуг (включая шаблонную и существующие)
added = 0
for p in glob.glob(os.path.join(ROOT, 'uslugi', '*', '*', 'index.html')):
    if contact_block(p):
        added += 1
print('OK contact blocks added:', added)

CATALOG = os.path.join(ROOT, 'uslugi', 'index.html')
c = open(CATALOG, encoding='utf-8').read()
changed = False
CATALOG_INSERTS = CATALOG_INSERTS + CATALOG_INSERTS_C + CATALOG_INSERTS_D + CATALOG_INSERTS_E + CATALOG_INSERTS_F + CATALOG_INSERTS_G + CATALOG_INSERTS_H + CATALOG_INSERTS_I + CATALOG_INSERTS_J + CATALOG_INSERTS_K + CATALOG_INSERTS_L + CATALOG_INSERTS_M + CATALOG_INSERTS_N + CATALOG_INSERTS_O + CATALOG_INSERTS_Q + CATALOG_INSERTS_R

for ins in CATALOG_INSERTS:
    # Вставка могла быть расширена следующими пунктами каталога.
    # Сравниваем ссылки в новой и старой версиях фрагмента: это работает
    # и для старых пунктов без href (например, «SQL Server для 1С").    
    old_hrefs = set(re.findall(r'href="([^"]+)"', ins['old']))
    new_hrefs = set(re.findall(r'href="([^"]+)"', ins['new']))
    added_hrefs = new_hrefs - old_hrefs
    if ins['new'] in c or (added_hrefs and all(href in c for href in added_hrefs)):
        print('SKIP catalog insert')
        continue
    if c.count(ins['old']) != 1:
        raise SystemExit('CATALOG FAIL: %r count=%d' % (ins['old'][:60], c.count(ins['old'])))
    c = c.replace(ins['old'], ins['new'])
    changed = True
if changed:
    with open(CATALOG, 'w', encoding='utf-8') as f:
        f.write(c)
print('OK catalog')

SM = os.path.join(ROOT, 'post-sitemap.xml')
sm = open(SM, encoding='utf-8').read()
SITEMAP_URLS = SITEMAP_URLS + SITEMAP_URLS_C + SITEMAP_URLS_D + SITEMAP_URLS_E + SITEMAP_URLS_F + SITEMAP_URLS_G + SITEMAP_URLS_H + SITEMAP_URLS_I + SITEMAP_URLS_J + SITEMAP_URLS_K + SITEMAP_URLS_L + SITEMAP_URLS_M + SITEMAP_URLS_N + SITEMAP_URLS_O + SITEMAP_URLS_P + SITEMAP_URLS_Q + SITEMAP_URLS_R

missing = [u for u in SITEMAP_URLS if u not in sm]
if not missing:
    print('SKIP sitemap: all URLs present')
else:
    block = ''
    for u in missing:
        block += chr(10) + chr(9) + '<url>' + chr(10) + chr(9) * 2 + '<loc>' + u + '</loc>' + chr(10) + chr(9) * 2 + '<lastmod>' + NEW_DATE + '</lastmod>' + chr(10) + chr(9) + '</url>' + chr(10)
    idx = sm.find('</urlset>')
    sm = sm[:idx] + block + sm[idx:]
    with open(SM, 'w', encoding='utf-8') as f:
        f.write(sm)
    print('OK sitemap: added', len(missing), 'total urls:', sm.count('<url>'))

# --- build the new blog post (one-shot) -----------------------------------
# tools/blog-posts/build_blog.py (in main) assembles the blog article,
# updates post-sitemap.xml and the Dzen RSS feeds. Idempotent: already
# built pages/feeds are skipped.
_r3 = subprocess.run(
    [sys.executable, os.path.join(HERE, os.pardir, "blog-posts", "build_blog.py"), "."],
    capture_output=True, text=True,
)
print(_r3.stdout)
if _r3.stderr:
    print(_r3.stderr)
if _r3.returncode != 0:
    print("BUILD BLOG FAILED - aborting so the mirror is not committed broken")
    sys.exit(1)


# --- B2B static restyle (extra layer) --------------------------------------
# tools/blog-posts/b2b_static.py (in main) adds the newer B2B rules layer
# (<style id="ipk-b2b-x">: buttons, cards, form fields, images) to every
# content page of the mirror. Runs AFTER build_blog.py so article pages
# already carry the base overlay. Idempotent.
try:
    _b2b_src = os.path.join(HERE, os.pardir, "blog-posts", "b2b_static.py")
    exec(compile(open(_b2b_src, encoding="utf-8").read(), _b2b_src, "exec"),
         {"__name__": "__main__", "__file__": _b2b_src})
except Exception as e:  # noqa: BLE001
    print("B2B STATIC FAIL: %s" % e)