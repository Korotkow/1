# p2 part F (20.12): NAV item "Акции" — header + footer menus on all pages.
# Inserted BEFORE the "Блог" item (both nav containers use the same li markup).
AKCII_LI = ('<li class="wp-block-navigation-item wp-block-navigation-link">'
            '<a class="wp-block-navigation-item__content" href="https://ipkorotkov.online/akcii/">'
            '<span class="wp-block-navigation-item__label">Акции</span></a></li>')
BLOG_LI = ('<li class="wp-block-navigation-item wp-block-navigation-link">'
           '<a class="wp-block-navigation-item__content" href="https://ipkorotkov.online/blog/">'
           '<span class="wp-block-navigation-item__label">Блог</span></a></li>')
import glob as _f_glob
_ins = _skip = _none = 0
for _f in _f_glob.glob('**/*.html', recursive=True):
    if not os.path.isfile(_f):
        continue
    with open(_f, encoding='utf-8', errors='replace') as _fh:
        _s = _fh.read()
    if AKCII_LI in _s:
        _skip += 1
        continue
    if BLOG_LI not in _s:
        _none += 1
        continue
    _s2 = _s.replace(BLOG_LI, AKCII_LI + BLOG_LI)
    with open(_f, 'w', encoding='utf-8') as _fh:
        _fh.write(_s2)
    _ins += 1
print('NAV AKCII: inserted %d pages (skip %d, no-blog-anchor %d)' % (_ins, _skip, _none))
