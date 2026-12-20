"""Header contact item: insert phone li into the header nav UL.

Runs at the end of the fix-mirror pipeline (via scripts/subprocess.py shim,
before svc_cta_fix). Idempotent by the 'ipk-nav-contact' marker; also bumps
the dark-neon.css cache version on pages still carrying the -3 suffix
(pages created after the main bump pass, e.g. newly published services).
"""
import os

NAV_KEY = 'wp-block-navigation__container is-responsive items-justified-right'
NAV_LI = (
    '<li class="wp-block-navigation-item wp-block-navigation-link ipk-nav-contact">'
    '<a class="wp-block-navigation-item__content" href="tel:+79641519362">'
    '<span class="wp-block-navigation-item__label">+7-964-151-93-62 Костя</span>'
    '</a></li>'
)
CSS_OLD, CSS_NEW = 'dark-neon.css?v=20261219-3', 'dark-neon.css?v=20261219-4'

inserted = bumped = already = 0
for root, dirs, files in os.walk('.'):
    dirs[:] = [d for d in dirs if d not in ('main-repo', '.git', '.well-known')]
    for name in files:
        if not name.endswith('.html'):
            continue
        path = os.path.join(root, name)
        try:
            with open(path, encoding='utf-8') as fh:
                s = fh.read()
        except Exception:
            continue
        changed = False
        if NAV_KEY in s and 'ipk-nav-contact' not in s:
            i = s.find('<ul class="' + NAV_KEY)
            if i != -1:
                j = s.find('>', i)
                if j != -1:
                    s = s[:j + 1] + NAV_LI + s[j + 1:]
                    inserted += 1
                    changed = True
        elif 'ipk-nav-contact' in s:
            already += 1
        if CSS_OLD in s:
            s = s.replace(CSS_OLD, CSS_NEW)
            bumped += 1
            changed = True
        if changed:
            with open(path, 'w', encoding='utf-8') as fh:
                fh.write(s)
print('NAV CONTACT: inserted %d, already %d, css bumped %d' % (inserted, already, bumped))
