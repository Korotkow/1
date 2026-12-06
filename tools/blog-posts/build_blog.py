# -*- coding: utf-8 -*-
"""Собирает статью блога из шаблона, обновляет post-sitemap.xml и RSS-ленту Дзена.
Запускается из checkout ветки gh-pages (ROOT = текущая рабочая директория)."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = os.getcwd()

from spec_blog import (SLUG, URL, OG_TITLE, TITLE, META_DESC, OG_DESC, IMG_ALT,
                       DATE_PUB_ISO, DATE_MOD_ISO, DATE_PUB_RSS, DATE_MOD_RSS,
                       BLOG_CAT_HREF, BLOG_CAT_TEXT, get_body)

OLD_SLUG = 'avtomatizaciya-otchetov-excel-python'
OLD_TITLE = 'Автоматизация отчётов и Excel на Python: как перестать считать руками'
OLD_META_DESC = ('Ручные отчёты в Excel съедают часы каждую неделю. Рассказываю, какие задачи '
                 'берёт на себя скрипт на Python, как он работает и что нужно, чтобы запустить '
                 'автоматизацию.')
OLD_OG_DESC = ('Ручные отчёты в Excel съедают часы каждую неделю. Какие задачи берёт на себя '
               'скрипт на Python и что нужно, чтобы запустить автоматизацию.')
OLD_IMG_ALT = 'Автоматизация отчётов: таблица, шестерёнка автоматизации и график'
OLD_DATE_MOD = '2026-12-05T00:00:00+00:00'
OLD_DATE_PUB = '2026-12-05T03:00:00+03:00'
OLD_AUTHOR_BLOCK = ('<div class="wp-block-group has-small-font-size is-layout-flex" '
                    'style="margin-bottom:var(--wp--preset--spacing--60)"><p>Автор: Константин '
                    'Коротков</p><p>·</p><p><a href="https://ipkorotkov.online/uslugi/programmirov'
                    'anie-avtomatizaciya/">Программирование и автоматизация</a></p></div>')
NEW_AUTHOR_BLOCK = ('<div class="wp-block-group has-small-font-size is-layout-flex" '
                    'style="margin-bottom:var(--wp--preset--spacing--60)"><p>Автор: Константин '
                    'Коротков</p><p>·</p><p><a href="' + BLOG_CAT_HREF + '">' + BLOG_CAT_TEXT
                    + '</a></p></div>')
OLD_H1 = '<h1 class="wp-block-post-title">' + OLD_TITLE + '</h1>'
NEW_H1 = '<h1 class="wp-block-post-title">' + OG_TITLE + '</h1>'
BODY_START = ('<div class="entry-content alignfull wp-block-post-content has-global-padding '
              'is-layout-constrained wp-block-post-content-is-layout-constrained">' + chr(10))
BODY_END = chr(10) + '</div>' + chr(10) + '</div>' + chr(10) + chr(10) + '</main>'


def rep(text, old, new, n):
    c = text.count(old)
    if c != n:
        raise SystemExit('FAIL count: %r -> %d (expected %d)' % (old[:60], c, n))
    return text.replace(old, new)


def build_page():
    tpl_path = os.path.join(ROOT, 'blog_template.html')
    if not os.path.exists(tpl_path):
        tpl_path = os.path.join(ROOT, 'blog', 'avtomatizaciya-otchetov-excel-python', 'index.html')
        if not os.path.exists(tpl_path):
            raise SystemExit('FAIL: blog template not found (template or live article)')
    s = open(tpl_path, encoding='utf-8').read()
    s = s.replace(OLD_SLUG, SLUG)
    if OLD_SLUG in s:
        raise SystemExit('FAIL: old slug left in page')
    s = rep(s, OLD_TITLE + ' | Коротков', TITLE, 1)
    s = rep(s, OLD_TITLE, OG_TITLE, 2)  # og:title + schema headline
    s = rep(s, OLD_META_DESC, META_DESC, 2)  # meta description + schema
    s = rep(s, OLD_OG_DESC, OG_DESC, 1)
    s = rep(s, OLD_IMG_ALT, IMG_ALT, 1)
    s = rep(s, OLD_DATE_MOD, DATE_MOD_ISO, 1)
    s = rep(s, OLD_DATE_PUB, DATE_PUB_ISO, 2)
    s = rep(s, OLD_AUTHOR_BLOCK, NEW_AUTHOR_BLOCK, 1)
    s = rep(s, OLD_H1, NEW_H1, 1)
    body = get_body()
    assert ']]>' not in body
    i = s.index(BODY_START) + len(BODY_START)
    j = s.index(BODY_END, i)
    s = s[:i] + body + s[j:]
    out_dir = os.path.join(ROOT, 'blog', SLUG)
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, 'index.html'), 'w', encoding='utf-8') as f:
        f.write(s)
    print('OK page: blog/' + SLUG)


def build_sitemap():
    p = os.path.join(ROOT, 'post-sitemap.xml')
    sm = open(p, encoding='utf-8').read()
    loc = '<loc>' + URL + '</loc>'
    if loc in sm:
        print('SKIP sitemap: already present')
        return
    block = (chr(9) + '<url>' + chr(10) + chr(9) * 2 + loc + chr(10) + chr(9) * 2
             + '<lastmod>' + DATE_MOD_ISO + '</lastmod>' + chr(10) + chr(9) * 2
             + '<image:image>' + chr(10) + chr(9) * 3
             + '<image:loc>' + URL + 'cover.webp</image:loc>' + chr(10) + chr(9) * 2
             + '</image:image>' + chr(10) + chr(9) + '</url>' + chr(10))
    idx = sm.find('</urlset>')
    sm = sm[:idx] + block + sm[idx:]
    open(p, 'w', encoding='utf-8').write(sm)
    print('OK sitemap, urls:', sm.count('<url>'))


def build_feed():
    item = ('<item><title>' + OG_TITLE + '</title><link>' + URL + '</link>'
            '<guid isPermaLink="true">' + URL + '</guid><pubDate>' + DATE_PUB_RSS
            + '</pubDate><description>' + OG_DESC + '</description>'
            '<enclosure url="' + URL + 'cover.webp" type="image/webp"/>'
            '<content:encoded><![CDATA[' + get_body() + ']]></content:encoded></item>')
    for fname in ('feed/dzen.xml', 'feed/dzen'):
        p = os.path.join(ROOT, fname)
        if not os.path.exists(p):
            print('SKIP feed:', fname, '(not found)')
            continue
        s = open(p, encoding='utf-8').read()
        if '<link>' + URL + '</link>' in s:
            print('SKIP feed:', fname, '(already present)')
            continue
        anchor = '<ttl>60</ttl>'
        idx = s.find(anchor)
        if idx == -1:
            raise SystemExit('FAIL feed anchor in ' + fname)
        s = s[:idx + len(anchor)] + item + s[idx + len(anchor):]
        s = rep(s, '<lastBuildDate>Sat, 05 Dec 2026 03:00:00 +0300</lastBuildDate>',
                '<lastBuildDate>' + DATE_MOD_RSS + '</lastBuildDate>', 1)
        open(p, 'w', encoding='utf-8').write(s)
        print('OK feed:', fname, 'items:', s.count('<item>'))


build_page()
build_sitemap()
build_feed()
