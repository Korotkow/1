# -*- coding: utf-8 -*-
"""Builds blog articles in the native WP look of ipkorotkov.online.

The page template is the live WP article (drone checklist post): the
script fetches it and applies per-article replacements (slug, titles,
meta, cover, dates, category terms), then swaps the article body.
Idempotent: a page already in the target state is not rewritten, and
sitemap/feed/blog-card additions are skipped when already present.
Runs from the gh-pages checkout root (ROOT = cwd).
"""
import os
import re
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = os.getcwd()

from articles import ARTICLES

BASE = 'https://ipkorotkov.online'
TPL_URL = BASE + '/zashchita-upravleniya-dronom-ot-perekhvata/'

# Template article fields that get replaced per article.
OLD_SLUG = 'zashchita-upravleniya-dronom-ot-perekhvata'
OLD_TITLE_FULL = 'Как защитить управление дроном от перехвата: чек-лист из 10 пунктов'
OLD_TITLE_SHORT = 'Как защитить управление дроном от перехвата: чек-лист'
OLD_META_DESC = ('Чек-лист защиты удалённого управления БПЛА: VPN, подпись пакетов MAVLink, '
                 'ключи, роли, исходящие соединения, журналы и пентест.')
OLD_IMG_ALT = 'Дрон в свете цифрового щита — защита управления от перехвата'
OLD_IMG_URL = 'https://ipkorotkov.online/wp-content/uploads/2026/11/cover-drone-security.webp'
OLD_IMG_ESC = r'https:\/\/ipkorotkov.online\/wp-content\/uploads\/2026\/11\/cover-drone-security.webp'
OLD_PUB = '2026-11-27T20:59:46+00:00'
OLD_MOD = '2026-11-30T13:29:44+00:00'
OLD_CAT_LINK = ('<a href="https://ipkorotkov.online/category/drony-i-bpla/" rel="tag">Дроны '
                'и БПЛА</a><span class="wp-block-post-terms__separator">, </span>')
OLD_CARD_LINE = ('<a href="https://ipkorotkov.online/zashchita-upravleniya-dronom-ot-'
                 'perekhvata/"><time datetime="2026-11-27T20:59:46+00:00">27 ноября, 2026'
                 '</time></a>')

ENTRY_START = ('<div class="entry-content alignfull wp-block-post-content has-global-padding '
               'is-layout-constrained wp-block-post-content-is-layout-constrained">')
NEXT_BLOCK = '<div class="wp-block-group alignwide is-layout-flow wp-block-group-is-layout-flow"'
GOOGLEKIT = '<!--[googlesitekit-end-of-content]-->'

# B2B restyle overlay (Kostya 07.12: business style). Palette swap only:
# yellow/purple accents -> corporate blue, softer cards/buttons/badges.
# NOTE: no backdrop-filter on .site-header — it turns the sticky header into
# a containing block for the fixed mobile menu overlay, which clips the
# menu list to the header height (bug found 08.12).
B2B_MARK = '<style id="ipk-b2b">'
B2B_CSS = (
    '<style id="ipk-b2b">'
    ':root{--wp--preset--color--accent-1:#3B82F6;'
    '--wp--preset--color--accent-2:#EEF2F8;'
    '--wp--preset--color--accent-3:#1E3A8A;'
    '--wp--preset--color--accent-5:#F7F9FC;}'
    'h1,h2{font-weight:800;letter-spacing:-.02em;line-height:1.15}'
    'h3,h4,h5,h6{font-weight:700;letter-spacing:-.01em}'
    '.kc-btn{background:#1E3A8A!important;color:#fff!important;'
    'border-radius:10px!important;font-weight:600!important;'
    'box-shadow:0 1px 2px rgba(15,23,42,.12);'
    'transition:background-color .18s ease,transform .18s ease}'
    '.kc-btn:hover{background:#16337A!important;transform:translateY(-1px)}'
    '.kc-card{border-radius:14px!important;box-shadow:0 1px 2px rgba(15,23,42,.05),'
    '0 10px 30px rgba(15,23,42,.06);transition:box-shadow .2s ease,transform .2s ease}'
    '.kc-card:hover{transform:translateY(-3px);'
    'box-shadow:0 2px 4px rgba(15,23,42,.06),0 16px 40px rgba(15,23,42,.10)}'
    '.kc-tag{background:rgba(30,58,138,.07)!important;color:#1E3A8A!important;'
    'border-radius:999px!important;padding:.25rem .7rem;font-size:.72rem;font-weight:600}'
    '.kc-eyebrow{color:#1E3A8A!important}'
    '.new-articles,.new-article{border-radius:14px}'
    '.new-article{transition:box-shadow .2s ease,transform .2s ease}'
    '.new-article:hover{transform:translateY(-2px);'
    'box-shadow:0 2px 4px rgba(15,23,42,.06),0 12px 32px rgba(15,23,42,.08)}'
    '.ipk-home .btn{background:#1E3A8A!important;color:#fff!important;font-weight:600!important;'
    'box-shadow:0 1px 2px rgba(15,23,42,.12)}'
    '.ipk-home .btn:hover{background:#16337A!important}'
    '.ipk-home .card{border-top:none!important;border:1px solid #E2E8F0!important;border-radius:14px!important;'
    'padding:22px 20px!important;background:#fff!important;'
    'box-shadow:0 1px 2px rgba(15,23,42,.05)!important;transition:box-shadow .2s ease,border-color .2s ease}'
    '.ipk-home .card:hover{border-color:#1E3A8A!important;'
    'box-shadow:0 12px 32px rgba(15,23,42,.08)!important}'
    '.ipk-home .step{border-top:none!important;border:1px solid #E2E8F0!important;border-radius:12px!important;'
    'padding:18px 20px!important;background:#fff!important;'
    'box-shadow:0 1px 2px rgba(15,23,42,.05)!important;transition:border-color .2s ease}'
    '.ipk-home .step:hover{border-color:#1E3A8A!important}'
    '.ipk-home .block,.ipk-home .cta{border-top-color:#E2E8F0!important}'
    '.ipk-home .kick{color:#1E3A8A!important;font-weight:700!important}'
    '.site-header{position:sticky;top:0;z-index:90;background:rgba(255,255,255,.92);'
    'border-bottom:1px solid #E2E8F0}'
    '.wp-block-site-title a{font-weight:800;letter-spacing:-.02em;color:#0F172A}'
    '.wp-block-navigation-item__label{font-weight:600;color:#334155;'
    'transition:color .18s ease}'
    '.wp-block-navigation-item__content:hover .wp-block-navigation-item__label{color:#1E3A8A}'
    '.wp-block-navigation__submenu-container{background:#fff!important;'
    'border:1px solid #E2E8F0!important;border-radius:12px!important;'
    'box-shadow:0 10px 30px rgba(15,23,42,.12)!important}'
    '</style>')

# Inline-style fixes: inline attrs override any stylesheet, so patch the markup:
# direction cards (border-left 3px), case images (220px), badges, CTA buttons,
# CTA panel — softer radii; yellow/violet badge fills -> unified blue tints.
B2B_REPLACES = [
    ('border-radius:4px;background:#fff;', 'border-radius:14px;background:#fff;'),
    ('margin:0 0 1.25rem;border-radius:4px;', 'margin:0 0 1.25rem;border-radius:12px;'),
    ('padding:.25rem .75rem;border-radius:4px;font-size:.75rem;',
     'padding:.25rem .75rem;border-radius:8px;font-size:.75rem;'),
    ('text-decoration:none;border-radius:4px;font-size:.9rem;font-weight:500;',
     'text-decoration:none;border-radius:12px;font-size:.95rem;font-weight:600;'),
    ('border:1px solid rgba(17,17,17,.06);border-radius:8px;',
     'border:1px solid rgba(17,17,17,.06);border-radius:16px;'),
    ('background:var(--wp--preset--color--contrast);color:var(--wp--preset--color--base);text-decoration:none;border-radius:12px;font-size:.95rem;font-weight:600;',
     'background:#1E3A8A;color:#fff;text-decoration:none;border-radius:12px;font-size:.95rem;font-weight:600;'),
    ('rgba(255,238,88,.2)', 'rgba(59,130,246,.1)'),
    ('rgba(80,58,168,.08)', 'rgba(30,58,138,.08)'),
]

B2B_EXTRA_CSS = (
    '<style id="ipk-b2b-inline-fix">'
    '[style*="border-left:3px"]{border-radius:14px!important;'
    'box-shadow:0 1px 2px rgba(15,23,42,.05),0 10px 30px rgba(15,23,42,.06);'
    'transition:box-shadow .2s ease,transform .2s ease}'
    '[style*="border-left:3px"]:hover{transform:translateY(-2px);'
    'box-shadow:0 2px 4px rgba(15,23,42,.06),0 12px 32px rgba(15,23,42,.08)}'
    '[style*="padding:.6rem 1.2rem"]{border-radius:12px!important}'
    '</style>')


def rep(s, old, new, n):
    c = s.count(old)
    if c == 0:
        # The live template page no longer contains this anchor at all —
        # either the article was rewritten by a later content pass or the
        # template URL serves something else. If we are merely removing a
        # fragment, nothing to remove is fine; otherwise the template is
        # not what this script was written against.
        if new == '':
            print('NOTE rep: %r not found (removal) - skipping' % old[:60])
            return s
        raise SystemExit('FAIL count: %r -> 0 (expected %d) - template mismatch' % (old[:70], n))
    if c != n:
        # The template page evolves (header/footer/CTA patches change how
        # many times an anchor occurs), so the hardcoded count drifts.
        # As long as the anchor exists, replacing ALL occurrences is the
        # correct behaviour for template cloning.
        print('NOTE rep: %r found %d times (expected %d) - replacing all' % (old[:50], c, n))
    return s.replace(old, new)


def fetch_template():
    req = urllib.request.Request(TPL_URL,
                                 headers={'User-Agent': 'Mozilla/5.0 (mirror-builder)'})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode('utf-8', 'ignore')


def read_body(name):
    with open(os.path.join(HERE, name), encoding='utf-8') as f:
        return f.read()


def strip_block(s, start_marker, label):
    """Remove a self-closing WP block (balanced <div>...</div)."""
    i = s.find(start_marker)
    if i == -1:
        print('SKIP strip: %s (not found)' % label)
        return s
    d = 0
    for m in re.finditer(r'<div\b[^>]*>|</div>', s[i:]):
        d += 1 if m.group(0).startswith('<div') else -1
        if d == 0:
            return s[:i] + s[i + m.end():]
    raise SystemExit('FAIL: closing div not found for %s' % label)


def build_page(a):
    slug = a['slug']
    out_path = os.path.join(ROOT, 'blog', slug, 'index.html')
    cover = BASE + '/blog/' + slug + '/cover.webp'
    og_title = a['og_title']
    title = og_title  # суффикс снят 21.12 (v3): блог без «| Коротков»
    s = fetch_template()

    # structural fixes (identical for every article)
    s = rep(s, 'postid-4577', '', 1)
    s = rep(s, OLD_CAT_LINK, '', 1)
    srcset_old = (r'srcset="' + OLD_IMG_URL + ' 1280w, https://ipkorotkov.online/wp-content/'
                  'uploads/2026/11/cover-drone-security-300x180.webp 300w, https://'
                  'ipkorotkov.online/wp-content/uploads/2026/11/cover-drone-security-'
                  '1024x614.webp 1024w, https://ipkorotkov.online/wp-content/uploads/2026/'
                  '11/cover-drone-security-768x461.webp 768w" sizes="(max-width: 1280px) '
                  '100vw, 1280px"')
    s = rep(s, srcset_old, 'srcset="' + cover + ' 1200w" sizes="(max-width: 1200px) 100vw, 1200px"', 1)
    s = rep(s, 'content="1280"', 'content="1200"', 1)
    s = rep(s, 'content="768"', 'content="750"', 1)
    s = rep(s, 'width="1280"', 'width="1200"', 1)
    s = rep(s, 'height="768"', 'height="750"', 1)
    s = rep(s, '"width":1280,"height":768', '"width":1200,"height":750', 1)
    s = rep(s, OLD_IMG_URL, cover, 2)
    s = rep(s, OLD_IMG_ESC, r'https:\/\/ipkorotkov.online\/blog\/' + slug + r'\/cover.webp', 4)
    # own card in the "Больше записей" list: our slug and publication date
    s = rep(s, OLD_CARD_LINE, '<a href="https://ipkorotkov.online/blog/' + slug + '/"><time datetime="'
            + a['date_pub_iso'] + '">' + a['date_pub_ru'] + '</time></a>', 1)
    s = rep(s, '"articleSection":["Дроны и БПЛА","ИТ"]', '"articleSection":["ИТ"]', 1)
    s = rep(s, OLD_SLUG, 'blog/' + slug, 18)
    # titles: full variant first (the short one is its prefix)
    s = rep(s, OLD_TITLE_FULL, og_title, 5)
    s = rep(s, '<meta property="og:title" content="' + OLD_TITLE_SHORT + '" />',
            '<meta property="og:title" content="' + og_title + '" />', 1)
    s = rep(s, '<title>' + OLD_TITLE_SHORT + '</title>', '<title>' + title + '</title>', 1)
    s = rep(s, '"name":"' + OLD_TITLE_SHORT + '"', '"name":"' + og_title + '"', 1)
    # meta description / og:description
    s = rep(s, '<meta property="og:description" content="' + OLD_META_DESC + '" />',
            '<meta property="og:description" content="' + a['og_desc'] + '" />', 1)
    s = rep(s, OLD_META_DESC, a['meta_desc'], 2)
    # dates
    s = rep(s, OLD_PUB, a['date_pub_iso'], 3)
    s = rep(s, OLD_MOD, a['date_mod_iso'], 3)
    # featured image alt (body) + schema caption
    s = rep(s, OLD_IMG_ALT, a['img_alt'], 2)
    # article body
    i_start = s.index(ENTRY_START)
    i_next = s.index(NEXT_BLOCK, i_start)
    old_chunk = s[i_start:i_next]
    i_goog = old_chunk.index(GOOGLEKIT)
    tail = old_chunk[i_goog - 3:]
    body = read_body(a['body_file'])
    if ']]>' in body:
        raise SystemExit('FAIL CDATA in body: %s' % a['body_file'])
    if body.startswith(ENTRY_START):
        body = body[len(ENTRY_START):]
    if body.count('<div') - body.count('</div>') != 0:
        raise SystemExit('FAIL body div balance: %s' % a['body_file'])
    if old_chunk.count('<div') - old_chunk.count('</div>') != 0:
        raise SystemExit('FAIL template div balance')
    s = s[:i_start] + ENTRY_START + body + tail + s[i_next:]

    # static mirror has no comment handler: drop the WP comment form block
    s = strip_block(s, '<div class="wp-block-comments wp-block-comments-query-loop"', 'comments')
    # prev/next links point to the template article's neighbours — drop too
    s = strip_block(s, NEXT_BLOCK, 'nav wrapper')
    # B2B restyle for article pages (same overlay as the homepage)
    s, _ = b2b_patch(s, slug)

    try:
        with open(out_path, encoding='utf-8') as f:
            cur = f.read()
    except FileNotFoundError:
        cur = None
    if cur == s:
        print('SKIP page: blog/' + slug + ' (up to date)')
        return
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(s)
    print('OK page: blog/' + slug + ' (%d chars)' % len(s))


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


def build_home_card(a):
    """Insert the article into the homepage "Новые материалы" block (idempotent)."""
    p = os.path.join(ROOT, 'index.html')
    if not os.path.isfile(p):
        print('SKIP home card: index.html not found')
        return
    s = open(p, encoding='utf-8').read()
    url = BASE + '/blog/' + a['slug'] + '/'
    if url in s:
        print('SKIP home card: ' + a['slug'])
        return
    anchor = '<div class="new-articles-grid">'
    c = s.count(anchor)
    if c != 1:
        raise SystemExit('FAIL home card: grid count %d' % c)
    i = s.index(anchor) + len(anchor)
    img = BASE + '/blog/' + a['slug'] + '/cover.webp'
    card = ('<article class="new-article"><a href="' + url + '"><img src="' + img
            + '" alt="Обложка статьи: ' + a['og_title'].replace('"', '') + '" loading="lazy"></a>'
            '<h3><a href="' + url + '">' + a['og_title'] + '</a></h3><p>' + a['og_desc'] + '</p>'
            '<a href="' + url + '">Читать статью →</a></article>')
    s = s[:i] + card + s[i:]
    open(p, 'w', encoding='utf-8').write(s)
    print('OK home card: ' + a['slug'])


def b2b_patch(s, label):
    """Apply the full B2B restyle to one page: inline fixes, inline-fix
    layer before </body>, and the head overlay (refreshed in place if
    an outdated copy is already present). Returns (s, changed)."""
    changed = False
    for old, new in B2B_REPLACES:
        n = s.count(old)
        if n:
            s = s.replace(old, new)
            changed = True
            print('B2B[%s]: %d x %r' % (label, n, old[-38:]))
    if 'ipk-b2b-inline-fix' not in s:
        j = s.find('</body>')
        if s.count('</body>') != 1 or j == -1:
            raise SystemExit('FAIL b2b[%s]: expected exactly 1 </body>' % label)
        s = s[:j] + B2B_EXTRA_CSS + s[j:]
        changed = True
        print('B2B[%s]: inline-fix layer injected' % label)
    else:
        print('B2B[%s]: inline-fix layer already present' % label)
    if B2B_MARK in s:
        i = s.index(B2B_MARK)
        j = s.index('</style>', i) + len('</style>')
        if ('.site-header{position:sticky;top:0;z-index:90;'
                'background:rgba(255,255,255,.92);border-bottom:1px solid #E2E8F0}'
                in s[i:j]):
            print('SKIP b2b overlay[%s]: up to date' % label)
        else:
            s = s[:i] + B2B_CSS + s[j:]
            changed = True
            print('OK b2b[%s]: overlay refreshed in place' % label)
    else:
        if s.count('</head>') != 1:
            raise SystemExit('FAIL b2b[%s]: expected exactly 1 </head>' % label)
        i = s.index('</head>')
        s = s[:i] + B2B_CSS + s[i:]
        changed = True
        print('OK b2b[%s]: overlay inserted into head' % label)
    return s, changed


def fix_home_articles():
    """Homepage "Новые материалы" clean-up: drop the "Реклама" label and
    show ALL article cards (one card per published article, so the block
    mirrors the services catalog count). Idempotent."""
    p = os.path.join(ROOT, 'index.html')
    if not os.path.isfile(p):
        print('SKIP home cards fix: index.html not found')
        return
    s = open(p, encoding='utf-8').read()
    changed = False
    label = ('<p class="new-articles-label" style="font-size:12px;color:#6b7280;'
             'margin:-2px 0 6px;letter-spacing:.04em">Реклама</p>')
    if label in s:
        s = s.replace(label, '')
        changed = True
        print('OK home: Реклама label removed')
    else:
        print('SKIP home: Реклама label not found')
    gi = s.find('<div class="new-articles-grid">')
    if gi == -1:
        raise SystemExit('FAIL: new-articles-grid not found')
    j = s.index('</section>', gi)
    seg = s[gi:j]
    parts = seg.split('<article class="new-article">')
    cards = parts[1:]
    if len(cards) > 4:
        head = parts[0] + ''.join('<article class="new-article">' + c for c in cards)
        if head.count('<div') - head.count('</div>') != 0:
            head += '</div>'
        s = s[:gi] + head + s[j:]
        changed = True
        print('OK home: kept all %d article cards (articles == services)' % len(cards))
    else:
        print('SKIP home: %d article cards (<=4)' % len(cards))
    if changed:
        open(p, 'w', encoding='utf-8').write(s)


def restyle_home():
    """B2B restyle pass for the homepage (idempotent)."""
    p = os.path.join(ROOT, 'index.html')
    if not os.path.isfile(p):
        print('SKIP b2b: index.html not found')
        return
    s = open(p, encoding='utf-8').read()
    s, changed = b2b_patch(s, 'home')
    if changed:
        open(p, 'w', encoding='utf-8').write(s)
        print('B2B: homepage restyled')


def restyle_file(rel_path, label):
    """B2B restyle pass for an arbitrary static page (idempotent)."""
    p = os.path.join(ROOT, rel_path)
    if not os.path.isfile(p):
        print('SKIP b2b[%s]: %s not found' % (label, rel_path))
        return
    s = open(p, encoding='utf-8').read()
    s, changed = b2b_patch(s, label)
    if changed:
        open(p, 'w', encoding='utf-8').write(s)
        print('B2B[%s]: restyled' % label)


for a in ARTICLES:
    build_page(a)
    build_sitemap(a)
    build_feed(a)
    build_blog_card(a)
for a in reversed(ARTICLES):
    build_home_card(a)
restyle_file('blog/index.html', 'blog-index')
fix_home_articles()
restyle_home()
print('BUILD ARTICLES DONE:', len(ARTICLES))
