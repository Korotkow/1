"""Remove the "| Коротков" brand suffix from article pages.

Runs at the very end of the fix-mirror chain (executed by the subprocess shim
AFTER svc_cta_fix.py): on all HTML files OUTSIDE /uslugi/ it removes the
suffixes " | Коротков" and " | Константин Коротков" from <title>,
og:title / twitter:title, meta description, JSON-LD
name/headline/breadcrumb names and the visible post-title link.
Idempotent by nature: after removal the pattern is gone. The footer
copyright ("© 2026 Коротков Константин Сергеевич") does not match the
pattern and stays untouched. uslugi/ pages are skipped: they use the
"| Помощь специалиста" suffix set by svc_cta_fix.py.
"""
import os

SUF_LONG = " | Константин Коротков"
SUF_SHORT = " | Коротков"


def main():
    n_files = 0
    n_subs = 0
    for root, _dirs, files in os.walk("."):
        rel = root.replace("\\", "/")
        if rel == "./uslugi" or rel.startswith("./uslugi/"):
            continue
        for fn in files:
            if not fn.endswith(".html"):
                continue
            path = os.path.join(root, fn)
            try:
                s = open(path, encoding="utf-8").read()
            except Exception:
                continue
            n = s.count(SUF_LONG) + s.count(SUF_SHORT)
            if not n:
                continue
            open(path, "w", encoding="utf-8").write(
                s.replace(SUF_LONG, "").replace(SUF_SHORT, "")
            )
            n_files += 1
            n_subs += n
    print("ARTICLE SUFFIX: removed %d occurrence(s) in %d file(s) outside uslugi/" % (n_subs, n_files))


main()
