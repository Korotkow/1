# -*- coding: utf-8 -*-
"""Builds blog articles from the ARTICLES manifest (tools/blog-posts/articles.py).

Each manifest entry has its own spec fields and body file
(body_<slug>.html in this directory). The page is assembled from the
blog template (ROOT/blog_template.html or the live article page),
post-sitemap.xml gets a <url> entry and feed/dzen.xml + feed/dzen get
an RSS item. A wp-block-post card is inserted at the top of /blog/.
Idempotent: already-built pages, sitemap entries, feed items and cards
are skipped. Runs from the gh-pages checkout root (ROOT = cwd).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = os.getcwd()

from articles import ARTICLES

BASE = 'https://ipkorotkov.online'

# Article used as the page template (replaced field by field).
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

OLD_EXCERPT = ('Ручные отчёты в Excel съедают часы каждую неделю. Какие задачи берёт на себя '
               'скрипт на Python и что нужно, чтобы запустить автоматизацию.')

OLD_CARD_ALT = 'Обложка статьи об автоматизации малого бизнеса'


def rep(text, old, new, n):
    c = text.count(old)
    if c != n:
        raise SystemExit('FAIL count: %r -> %d (expected %d)' % (old[:60], c, n))
    return text.replace(old, new)


def read_body(name):
    path = os.path.join(HERE, name)
    with open(path, encoding='utf-8') as f:
        b = f.read()
    assert ']]>' not in b, 'CDATA break in body %s' % name
    return b


def new_author_block(cat_href, cat_text):
    return ('<div class="wp-block-group has-small-font-size is-layout-flex" '
            'style="margin-bottom:var(--wp--preset--spacing--60)"><p>Автор: Константин '
            'Коротков</p><p>·</p><p><a href="' + cat_href + '">' + cat_text
            + '</a></p></div>')


def build_page(a):
    slug, url = a['slug'], BASE + '/blog/' + a['slug'] + '/'
    out_dir = os.path.join(ROOT, 'blog', slug)
    out_path = os.path.join(out_dir, 'index.html')
    if os.path.isfile(out_path):
        print('SKIP page: blog/' + slug + ' (already present)')
        return
    tpl_path = os.path.join(ROOT, 'blog_template.html')
    if not os.path.isfile(tpl_path):
        tpl_path = os.path.join(ROOT, 'blog', OLD_SLUG, 'index.html')
    if not os.path.isfile(tpl_path):
        raise SystemExit('FAIL: blog template not found (template or live article)')
    s = open(tpl_path, encoding='utf-8').read()
    s = s.replace(OLD_SLUG, slug)
    if OLD_SLUG in s:
        raise SystemExit('FAIL: old slug left in page %s' % slug)
    og_title = a['og_title']
    title = og_title + ' | Коротков'
    s = rep(s, OLD_TITLE + ' | Коротков', title, 1)
    s = rep(s, OLD_TITLE, og_title, 3)  # og:title + schema headline + h1
    s = rep(s, OLD_META_DESC, a['meta_desc'], 2)  # meta description + schema
    s = rep(s, OLD_OG_DESC, a['og_desc'], 1)
    s = rep(s, OLD_IMG_ALT, a['img_alt'], 1)
    s = rep(s, OLD_DATE_MOD, a['date_mod_iso'], 1)
    s = rep(s, OLD_DATE_PUB, a['date_pub_iso'], 2)
    s = rep(s, OLD_AUTHOR_BLOCK, new_author_block(a['cat_href'], a['cat_text']), 1)
    body = read_body(a['body_file'])
    start = ('<div class="entry-content alignfull wp-block-post-content has-global-padding '
             'is-layout-constrained wp-block-post-content-is-layout-constrained">' + chr(10))
    end = chr(10) + '</div>' + chr(10) + '</div>' + chr(10) + chr(10) + '</main>'
    i = s.index(start) + len(start)
    j = s.index(end, i)
    s = s[:i] + body + s[j:]
    os.makedirs(out_dir, exist_ok=True)
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(s)
    print('OK page: blog/' + slug)


def build_sitemap(a):
    p = os.path.join(ROOT, 'post-sitemap.xml')
    sm = open(p, encoding='utf-8').read()
    loc = '<loc>' + BASE + '/blog/' + a['slug'] + '/</loc>'
    if loc in sm:
        print('SKIP sitemap: blog/' + a['slug'])
        return
    block = (chr(9) + '<url>' + chr(10) + chr(9) * 2 + loc + chr(10) + chr(9) * 2
             + '<lastmod>' + a['date_mod_iso'] + '</lastmod>' + chr(10) + chr(9) * 2
             + '<image:image>' + chr(10) + chr(9) * 3
             + '<image:loc>' + BASE + '/blog/' + a['slug'] + '/cover.webp</image:loc>'
             + chr(10) + chr(9) * 2 + '</image:image>' + chr(10) + chr(9) + '</url>'
             + chr(10))
    idx = sm.find('</urlset>')
    sm = sm[:idx] + block + sm[idx:]
    open(p, 'w', encoding='utf-8').write(sm)
    print('OK sitemap: blog/' + a['slug'] + ', urls:', sm.count('<url>'))


def build_feed(a):
    url = BASE + '/blog/' + a['slug'] + '/'
    item = ('<item><title>' + a['og_title'] + '</title><link>' + url + '</link>'
            '<guid isPermaLink="true">' + url + '</guid><pubDate>' + a['date_pub_rss']
            + '</pubDate><description>' + a['og_desc'] + '</description>'
            + '<enclosure url="' + url + 'cover.webp" type="image/webp"/>'
            + '<content:encoded><![CDATA[' + read_body(a['body_file']) + ']]></content:encoded></item>')
    for fname in ('feed/dzen.xml', 'feed/dzen'):
        p = os.path.join(ROOT, fname)
        if not os.path.isfile(p):
            print('SKIP feed: ' + fname + ' (not found)')
            continue
        s = open(p, encoding='utf-8').read()
        if '<link>' + url + '</link>' in s:
            print('SKIP feed: ' + fname + ' (already present)')
            continue
        anchor = '<ttl>60</ttl>'
        idx = s.find(anchor)
        if idx == -1:
            raise SystemExit('FAIL feed anchor in ' + fname)
        s = s[:idx + len(anchor)] + item + s[idx + len(anchor):]
        # update lastBuildDate (single occurrence)
        import re
        m = re.search(r'<lastBuildDate>[^<]+</lastBuildDate>', s)
        if not m:
            raise SystemExit('FAIL: lastBuildDate not found in ' + fname)
        s = s[:m.start()] + '<lastBuildDate>' + a['date_mod_rss'] + '</lastBuildDate>' + s[m.end():]
        open(p, 'w', encoding='utf-8').write(s)
        print('OK feed: ' + fname + ' (items: %d)' % s.count('<item>'))


def build_blog_card(a):
    """Insert a wp-block-post card at the top of /blog/ (idempotent)."""
    p = os.path.join(ROOT, 'blog', 'index.html')
    if not os.path.isfile(p):
        print('SKIP blog card: index.html not found')
        return
    s = open(p, encoding='utf-8').read()
    url = BASE + '/blog/' + a['slug'] + '/'
    if url in s:
        print('SKIP blog card: ' + a['slug'] + ' (already present)')
        return
    import re
    proto_start = s.find('<li class="wp-block-post')
    if proto_start == -1:
        raise SystemExit('FAIL: no wp-block-post card found in blog/index.html')
    proto_end = s.find('</li>', proto_start)
    if proto_end == -1:
        raise SystemExit('FAIL: card end not found')
    proto = s[proto_start:proto_end + len('</li>')]
    m = re.search(r'href="' + BASE + r'/blog/([a-z0-9-]+)/"', proto)
    if not m:
        raise SystemExit('FAIL: prototype card slug not found')
    p_slug = m.group(1)
    p_old_url = BASE + '/blog/' + p_slug + '/'
    card = proto.replace(p_old_url, url)
    card = re.sub(r'alt="[^"]*"', 'alt="Обложка статьи: ' + a['og_title'].replace('"', '') + '"', card)
    card = re.sub(r'(<h2[^>]*wp-block-post-title[^>]*><a[^>]*>)[^<]*(</a>)',
                  lambda mm: mm.group(1) + a['og_title'] + mm.group(2), card, count=1)
    card = re.sub(r'(<p class="wp-block-post-excerpt__excerpt">)[^<]*(</p>)',
                  lambda mm: mm.group(1) + a['og_desc'] + mm.group(2), card, count=1)
    if p_old_url in card:
        raise SystemExit('FAIL: prototype url left in card %s' % a['slug'])
    s = s[:proto_start] + card + s[proto_start:]
    open(p, 'w', encoding='utf-8').write(s)
    print('OK blog card: ' + a['slug'] + ' (cards: %d)' % s.count('<li class="wp-block-post'))


for a in ARTICLES:
    build_page(a)
    build_sitemap(a)
    build_feed(a)
    build_blog_card(a)
print('BUILD ARTICLES DONE:', len(ARTICLES))
