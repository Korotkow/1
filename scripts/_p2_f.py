# p2 part F v2 (20.12): NAV item "Акции" — header + footer menus on all pages.
# v2: tolerant matching for the "Блог" item (Kostya hand-edits may have extra spaces
# inside the a tag, e.g. 'content"  href='); regex handles 1+ spaces and order.
AKCII_LI = ('<li class="wp-block-navigation-item wp-block-navigation-link">'
            '<a class="wp-block-navigation-item__content" href="https://ipkorotkov.online/akcii/">'
            '<span class="wp-block-navigation-item__label">Акции</span></a></li>')
AKCII_MARK = '/akcii/"><span class="wp-block-navigation-item__label">Акции'
import glob as _f_glob, re as _f_re
_BLOG_RE = _f_re.compile(r'<li class="wp-block-navigation-item wp-block-navigation-link">\s*'
    r'<a class="wp-block-navigation-item__content"\s+href="https://ipkorotkov\.online/blog/">'
    r'<span class="wp-block-navigation-item__label">Блог</span></a></li>')
_ins = _skip = _none = 0
for _f in _f_glob.glob('**/*.html', recursive=True):
    if not os.path.isfile(_f):
        continue
    with open(_f, encoding='utf-8', errors='replace') as _fh:
        _s = _fh.read()
    if AKCII_MARK in _s:
        _skip += 1
        continue
    _hits = list(_BLOG_RE.finditer(_s))
    if not _hits:
        _none += 1
        continue
    _out = []
    _pos = 0
    for _m in _hits:
        _out.append(_s[_pos:_m.start()])
        _out.append(AKCII_LI)
        _out.append(_m.group(0))
        _pos = _m.end()
    _out.append(_s[_pos:])
    with open(_f, 'w', encoding='utf-8') as _fh:
        _fh.write(''.join(_out))
    _ins += 1
print('NAV AKCII v2: inserted %d pages (skip %d, no-blog-anchor %d)' % (_ins, _skip, _none))
