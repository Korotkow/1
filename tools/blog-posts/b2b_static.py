# -*- coding: utf-8 -*-
"""B2B restyle pass 2+3: extra-rules layer for all content pages.

Runs from tools/build-services/build_services.py AFTER build_blog.py, so
article pages already carry the base B2B overlay. Adds a separate
<style id="ipk-b2b-x"> layer with the newer rules (blue buttons, card
shadows/borders, form fields, images, eyebrow paragraphs) plus the mobile
fix (slim paddings under 600px, left-aligned burger menu) to every page
of the mirror. Idempotent: an up-to-date layer is skipped.

Also restores pages that were imported into the mirror truncated (no
footer / closing tags): their template tail is rebuilt from a full page
of the same family, so subsequent runs treat them as normal pages.
"""
import glob
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = os.getcwd()

from build_blog import restyle_file  # noqa: E402  (executed as a script)

B2B_X_MARK = '<style id="ipk-b2b-x">'
B2B_X_UPDATE = '/*ipk-mobfix*/'
B2B_X_CSS = (
    B2B_X_MARK +
    '.wp-block-button__link{background:#1E3A8A!important;color:#fff!important;'
    'border-radius:12px!important;font-weight:600!important;'
    'box-shadow:0 1px 2px rgba(15,23,42,.12);'
    'transition:background-color .18s ease,transform .18s ease}'
    '.wp-block-button__link:hover{background:#16337A!important;transform:translateY(-1px)}'
    '.wp-block-group[style*="border-radius:18px"]{'
    'box-shadow:0 1px 2px rgba(15,23,42,.05),0 10px 30px rgba(15,23,42,.06)!important;'
    'border-color:#E2E8F0!important;transition:box-shadow .2s ease,border-color .2s ease}'
    '.wp-block-group[style*="border-radius:18px"]:hover{border-color:#1E3A8A!important;'
    'box-shadow:0 12px 32px rgba(15,23,42,.09)!important}'
    '.wp-block-paragraph.has-accent-4-color.has-small-font-size{color:#1E3A8A!important;'
    'font-weight:600;letter-spacing:.03em}'
    '.cf-field input,.cf-field textarea,.cf-field select{border-radius:10px!important;'
    'border-color:#CBD5E1!important}'
    '.cf-field input:focus,.cf-field textarea:focus,.cf-field select:focus{border-color:#1E3A8A!important;'
    'box-shadow:0 0 0 3px rgba(59,130,246,.15)!important;outline:none}'
    '.cf-heading{font-weight:800;letter-spacing:-.02em}'
    '.wp-block-image img{border-radius:12px;'
    'box-shadow:0 1px 2px rgba(15,23,42,.06),0 8px 24px rgba(15,23,42,.08)}'
    '@media(max-width:781px){'
    '.is-menu-open .wp-block-navigation__responsive-container-content,'
    '.is-menu-open .wp-block-navigation__container,'
    '.is-menu-open .wp-block-page-list,'
    '.is-menu-open .wp-block-navigation-item,'
    '.is-menu-open .wp-block-navigation__submenu-container{align-items:flex-start!important;justify-content:flex-start!important}'
    '.is-menu-open .wp-block-navigation-item__content{display:block;width:100%}}'
    '/*ipk-mobfix*/'
    '@media(max-width:600px){'
    'body main.wp-block-group{padding-left:14px!important;padding-right:14px!important}'
    'body main .wp-block-group.alignfull.has-global-padding{padding-left:14px!important;padding-right:14px!important;margin-left:-14px!important;margin-right:-14px!important}'
    'body main .entry-content.has-global-padding{margin-left:0!important;margin-right:0!important;padding-left:14px!important;padding-right:14px!important}'
    'body .ipk-home{padding-left:14px!important;padding-right:14px!important}'
    'body .kc-section{padding-left:14px!important;padding-right:14px!important}'
    'body .kc-card{padding-left:14px!important;padding-right:14px!important}}'
    '@media(max-width:380px){'
    'body .kc-section{padding-left:10px!important;padding-right:10px!important}'
    'body .kc-card{padding-left:10px!important;padding-right:10px!important}'
    'body .kc-kicker{letter-spacing:.04em}}'
    '</style>')

# Pages imported into the mirror truncated (content ends at </main>, no
# footer/closing tags). Value = a full page of the same family whose tail
# (everything after the closing </main>) is used for the restore.
RESTORE_TAIL_SOURCES = {
    'blog/kak-podgotovit-chertezh-dlya-3d-modeli/index.html':
        'blog/vps-dlya-biznesa-kak-vybrat/index.html',
    'uslugi/1s-avtomatizaciya-ucheta/index.html':
        'uslugi/sozdanie-sajtov/index.html',
    'uslugi/publikaciya-prilozhenij/index.html':
        'uslugi/sozdanie-sajtov/index.html',
    'uslugi/servery-vps-vpn/index.html':
        'uslugi/sozdanie-sajtov/index.html',
    'uslugi/3d-modelirovanie/3d-model-po-foto/index.html':
        'uslugi/sozdanie-sajtov/index.html',
    'uslugi/3d-modelirovanie/dorabotka-ispravlenie-3d-modeli/index.html':
        'uslugi/sozdanie-sajtov/index.html',
}


def patch_x(s, label):
    """Insert or refresh the extra B2B layer before </head>."""
    if B2B_X_MARK in s:
        i = s.index(B2B_X_MARK)
        j = s.index('</style>', i) + len('</style>')
        if B2B_X_UPDATE in s[i:j]:
            print('SKIP b2b-x[%s]: up to date' % label)
            return s, False
        s = s[:i] + B2B_X_CSS + s[j:]
        print('OK b2b-x[%s]: layer refreshed' % label)
        return s, True
    if s.count('</head>') != 1:
        print('SKIP b2b-x[%s]: unexpected page structure' % label)
        return s, False
    i = s.index('</head>')
    print('OK b2b-x[%s]: layer inserted' % label)
    return s[:i] + B2B_X_CSS + s[i:], True


def page_rels():
    rels = set()
    for pat in ('*.html', 'about/index.html', 'contacts/index.html',
                'portfolio/index.html', 'blog/index.html', 'blog/*/index.html',
                'uslugi/index.html', 'uslugi/*/index.html',
                'uslugi/*/*/index.html'):
        for p in glob.glob(os.path.join(ROOT, pat)):
            rels.add(os.path.relpath(p, ROOT).replace(os.sep, '/'))
    return sorted(rels)


def restore_truncated_pages():
    """Rebuild template tails of pages truncated at import time."""
    tails = {}
    ok = True
    for src in set(RESTORE_TAIL_SOURCES.values()):
        sp = os.path.join(ROOT, src)
        if not os.path.isfile(sp):
            print('FAIL restore[%s]: tail source missing' % src)
            ok = False
            continue
        t = open(sp, encoding='utf-8').read()
        if '</body>' not in t:
            print('FAIL restore[%s]: tail source truncated' % src)
            ok = False
            continue
        i = t.rfind('</main>')
        tails[src] = t[i + len('</main>'):]
    if not ok:
        print('Restore aborted: tail sources unavailable')
        return
    n = 0
    for rel, src in RESTORE_TAIL_SOURCES.items():
        p = os.path.join(ROOT, rel)
        if not os.path.isfile(p):
            continue
        s = open(p, encoding='utf-8').read()
        if '</body>' in s:
            continue
        s = s.replace('</head></head>', '</head>', 1)
        i = s.rfind('</main>')
        if i < 0:
            print('SKIP restore[%s]: no </main>' % rel)
            continue
        s = s[:i + len('</main>')] + tails[src]
        open(p, 'w', encoding='utf-8').write(s)
        print('OK restore[%s]: footer tail restored from %s' % (rel, src))
        n += 1
    print('Restore done: %d pages' % n)


def restyle_static_pages():
    n = 0
    for rel in page_rels():
        p = os.path.join(ROOT, rel)
        if not os.path.isfile(p):
            continue
        s0 = open(p, encoding='utf-8').read()
        if s0.count('</head>') != 1:
            print('SKIP b2b-static[%s]: unexpected page structure' % rel)
            continue
        full = s0.count('</body>') == 1  # truncated pages: mobile layer only
        if full:
            restyle_file(rel, rel)  # base B2B layer from build_blog
            s = open(p, encoding='utf-8').read()
        else:
            print('PARTIAL b2b-static[%s]: no </body>, mobile layer only' % rel)
            s = s0
        s, changed = patch_x(s, rel)
        if changed:
            open(p, 'w', encoding='utf-8').write(s)
            n += 1
    print('B2B static restyle done: %d pages updated' % n)


restore_truncated_pages()
restyle_static_pages()
