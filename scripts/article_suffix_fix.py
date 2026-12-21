"""Brand suffix handling for pages outside /uslugi/.

Runs at the very end of the fix-mirror chain (executed by the subprocess shim
AFTER svc_cta_fix.py). Two steps:

1. Strip the old suffixes " | Коротков" and " | Константин Коротков" from all
   HTML files OUTSIDE /uslugi/ (titles, og:title / twitter:title, meta
   description, JSON-LD name/headline/breadcrumb names and any visible
   title-bearing markup).
2. Re-add the service suffix " | Помощь специалиста" to the COMMERCIAL pages
   below (service cluster pages on root level, product pages, homepage).
   Informational articles stay clean. Idempotent: both steps check before
   writing. The footer copyright ("© 2026 Коротков Константин Сергеевич")
   does not match the patterns and stays untouched.
"""
import os
import re

SUF_LONG = " | Константин Коротков"
SUF_SHORT = " | Коротков"
SUF_SRV = " | Помощь специалиста"

# Pages that offer a service (not informational articles): keep the
# "Помощь специалиста" suffix in <title>, og:title, twitter:title and
# JSON-LD page name, same as /uslugi/ pages.
COMMERCIAL = {
    "index.html",
    "3d-model-detali-po-chertezhu-kompas-3d/index.html",
    "avtomaticheskoe-formirovanie-excel-otchetov-iz-bazy-dannyh-python/index.html",
    "avtomatizaciya-dokumentooborota-python/index.html",
    "avtomatizaciya-excel-na-python/index.html",
    "avtomatizaciya-klientskoj-bazy-python/index.html",
    "avtomatizaciya-kommercheskih-predlozhenij-schetov-python/index.html",
    "avtomatizaciya-obrabotki-fajlov-python/index.html",
    "avtomatizaciya-obrabotki-prajs-listov-python/index.html",
    "avtomatizaciya-obrabotki-zakazov-internet-magazina-python/index.html",
    "avtomatizaciya-obrabotki-zayavok-iz-pochty-python/index.html",
    "avtomatizaciya-otchetov-python-excel/index.html",
    "avtomatizaciya-proverki-ispravleniya-dannyh-excel-python/index.html",
    "avtomatizaciya-regulyarnyh-otchetov-python/index.html",
    "avtomatizaciya-rutinnyh-zadach-na-python/index.html",
    "avtomatizaciya-sbora-obrabotki-dannyh-iz-raznyh-istochnikov-python/index.html",
    "avtomatizaciya-sbora-zayavok-s-sajta/index.html",
    "avtomatizaciya-skladskogo-ucheta-python/index.html",
    "avtomatizaciya-ucheta-rashodov-python/index.html",
    "avtomatizaciya-ucheta-zayavok-i-zadach-python/index.html",
    "blog/3d-modelirovanie-po-chertezhu/index.html",
    "dorabotka-wordpress-ispravlenie-oshibok-optimizaciya/index.html",
    "integraciya-python-wordpress-avtomatizaciya/index.html",
    "integraciya-sajta-s-crm/index.html",
    "messenger/index.html",
    "monitoring-cen-konkurentov/index.html",
    "monitoring-izmenenij-na-sajte-python/index.html",
    "monitoring-nalichiya-tovarov-konkurentov-python/index.html",
    "obsluzhivanie-windows-linux-serverov/index.html",
    "parser-cen/index.html",
    "parsing-dannyh-na-python/index.html",
    "razrabotka-sajta-wordpress-etapy-struktura-zapusk/index.html",
    "sverka-bankovskih-vypisok-python/index.html",
    "telegram-bot-python-razrabotka-avtomatizaciya/index.html",
    "telegram-uvedomleniya-o-novyh-zakazah-zayavkah-python/index.html",
}


def _strip_suffixes(path):
    s = open(path, encoding="utf-8", errors="replace").read()
    n = s.count(SUF_LONG) + s.count(SUF_SHORT)
    if not n:
        return 0
    open(path, "w", encoding="utf-8").write(s.replace(SUF_LONG, "").replace(SUF_SHORT, ""))
    return n


def _add_service_suffix(path):
    try:
        s = open(path, encoding="utf-8", errors="replace").read()
    except Exception:
        return "READ FAIL"
    m = re.search(r"<title>(.*?)</title>", s, re.S)
    if not m:
        return "NO TITLE"
    base = m.group(1).strip()
    if not base or SUF_SRV in base:
        return "OK"
    n = 0
    old_title = "<title>%s</title>" % base
    new_title = "<title>%s%s</title>" % (base, SUF_SRV)
    if old_title in s:
        s = s.replace(old_title, new_title, 1)
        n += 1
    pat_meta = [
        ('property="og:title" content="%s"' % base, 'property="og:title" content="%s%s"' % (base, SUF_SRV)),
        ('content="%s" property="og:title"' % base, 'content="%s%s" property="og:title"' % (base, SUF_SRV)),
        ('name="twitter:title" content="%s"' % base, 'name="twitter:title" content="%s%s"' % (base, SUF_SRV)),
        ('content="%s" name="twitter:title"' % base, 'content="%s%s" name="twitter:title"' % (base, SUF_SRV)),
    ]
    for old, new in pat_meta:
        if old in s:
            s = s.replace(old, new)
            n += 1
    b = re.escape(base)
    s, k = re.subn(r'("name"\s*:\s*")%s"' % b, lambda mm: mm.group(1) + base + SUF_SRV + '"', s)
    n += k
    s, k = re.subn(r'("headline"\s*:\s*")%s"' % b, lambda mm: mm.group(1) + base + SUF_SRV + '"', s)
    n += k
    if n:
        open(path, "w", encoding="utf-8").write(s)
    return "%d spot(s)" % n


def main():
    n_files = 0
    n_subs = 0
    for root, _dirs, files in os.walk("."):
        rel = root.replace("\\", "/")
        if rel == "./uslugi" or rel.startswith("./uslugi/"):
            continue
        if rel == "./main-repo" or rel.startswith("./main-repo/"):
            continue
        for fn in files:
            if not fn.endswith(".html"):
                continue
            k = _strip_suffixes(os.path.join(root, fn))
            if k:
                n_files += 1
                n_subs += k
    print("ARTICLE SUFFIX: stripped %d occurrence(s) in %d file(s) outside uslugi/" % (n_subs, n_files))

    done = 0
    for rel_path in sorted(COMMERCIAL):
        if not os.path.isfile(rel_path):
            print("ARTICLE SUFFIX: COMMERCIAL PAGE MISSING: %s" % rel_path)
            continue
        res = _add_service_suffix(rel_path)
        done += 1
        print("ARTICLE SUFFIX: %s -> %s" % (rel_path, res))
    print("ARTICLE SUFFIX: service suffix processed %d/%d commercial page(s)" % (done, len(COMMERCIAL)))


main()
