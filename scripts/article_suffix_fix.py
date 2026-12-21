"""Brand suffix automation (v3).

Runs at the very end of the fix-mirror chain (executed by the subprocess shim
AFTER svc_cta_fix.py, so content patches and the /uslugi/ BRAND SUFFIX
replacement have already been applied).

Rules:
1. Strip the legacy personal suffixes " | Коротков" and
   " | Константин Коротков" from all HTML files OUTSIDE /uslugi/
   (<title>, og:title / twitter:title, meta description, JSON-LD
   name/headline/breadcrumb names and visible title-bearing markup).
2. Ensure the service suffix " | Помощь специалиста":
   - on EVERY page under /uslugi/: if a title still ends with the legacy
     site-name tail ("| Услуги программиста удалённо"), the tail is replaced
     by the service suffix; otherwise the suffix is appended. og:title /
     twitter:title are aligned to the final title. New or patched service
     pages therefore get the suffix automatically even if no old suffix was
     present to replace.
   - on every root-level page (index.html or X/index.html) that is NOT under
     /blog/ and NOT listed in KEEP_CLEAN below. Newly published root service
     pages get the suffix automatically.
   /blog/ pages stay clean unless explicitly listed in COMMERCIAL (the only
   such page today is blog/3d-modelirovanie-po-chertezhu, which offers a
   service). New informational pages must be published under /blog/ or added
   to KEEP_CLEAN.
3. Everything is idempotent: pages that already carry the suffix (or must
   stay clean) are not rewritten. The footer copyright
   ("© 2026 Коротков Константин Сергеевич") does not match the strip
   patterns and stays untouched.
"""
import os
import re

SUF_LONG = " | Константин Коротков"
SUF_SHORT = " | Коротков"
SUF_SRV = " | Помощь специалиста"

SKIP_DIRS = {"main-repo", "wp-admin", "wp-includes", "wp-content"}

# Root-level pages that must stay WITHOUT the service suffix: informational
# articles and guides, personal / partner / meta pages, thank-you page and
# legacy mirror copies. Everything else on the root level is treated as a
# service page and gets the suffix automatically.
KEEP_CLEAN = {
    "about", "akcii", "partneram", "contacts", "contact", "services",
    "sitemap", "ipkorotkov-site (1)", "privacy-policy", "portfolio",
    "kak-vybrat-vps-dlya-vpn", "rabota-s-api-na-python",
    "sozdanie-sajta-na-wordpress-etapy", "chto-oformit-pered-poletami-drona",
    "dron-stanciya-avtonomnyj-dron-v-bokse",
    "kak-upravlyat-dronom-udalyonno-cherez-internet",
    "kak-vylozhit-prilozhenie-v-google-play-2026",
    "kartochki-tovarov-dlya-marketpleysov", "oblyot-lep-dronom-udalyonno",
    "remote-robotics", "skolko-stoit-vylozhit-prilozhenie-2026",
    "svyaz-dlya-drona-lte-5g-rezervirovanie",
    "zashchita-upravleniya-dronom-ot-perekhvata", "thanks.html",
}

# Explicit list of service pages (safety net from v2: these pages always get
# the suffix even if the rules change). Includes the homepage and the one
# commercial page that lives under /blog/.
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

# Legacy site-name tail that should be REPLACED by the service suffix
# (only inside /uslugi/), e.g. "X | Услуги программиста удалённо".
_LEG_TAIL = r"\s*\|\s*Услуги программиста(?: удалённо| удаленно)?"


def _strip_suffixes(path):
    s = open(path, encoding="utf-8", errors="replace").read()
    n = s.count(SUF_LONG) + s.count(SUF_SHORT)
    if not n:
        return 0
    open(path, "w", encoding="utf-8").write(s.replace(SUF_LONG, "").replace(SUF_SHORT, ""))
    return n


def _unify_legacy_tail(path):
    """Inside /uslugi/ only: replace a trailing legacy site-name segment
    ("| Услуги программиста ...") with the service suffix in <title>,
    og:title, twitter:title and JSON-LD name/headline values; og/twitter
    titles equal to the bare title are aligned to the final title."""
    s = open(path, encoding="utf-8", errors="replace").read()
    n = 0
    s, k = re.subn(r"(<title>.*?)" + _LEG_TAIL + r"(</title>)",
                   lambda m: m.group(1) + SUF_SRV + m.group(2), s, flags=re.S)
    n += k
    for attr in ('property="og:title"', 'name="twitter:title"'):
        s, k = re.subn(r'(%s content="[^"]*?)%s"' % (re.escape(attr), _LEG_TAIL),
                       lambda m: m.group(1) + SUF_SRV + '"', s)
        n += k
        s, k = re.subn(r'(content="[^"]*?)%s" %s' % (_LEG_TAIL, re.escape(attr)),
                       lambda m: m.group(1) + SUF_SRV + '" ' + attr, s)
        n += k
    s, k = re.subn(r'("(?:name|headline)"\s*:\s*"[^"]+?)%s"' % _LEG_TAIL,
                   lambda m: m.group(1) + SUF_SRV + '"', s)
    n += k
    # align og/twitter titles that still equal the bare title (no suffix)
    m = re.search(r"<title>(.*?)</title>", s, re.S)
    if m:
        t = m.group(1).strip()
        core = re.sub(_LEG_TAIL + r"$", "", t).strip()
        core = re.sub(r"\s*\|\s*Помощь специалиста$", "", core).strip()
        if core and core != t:
            for a in ('og:title', 'twitter:title'):
                for pat in (r'(property="%s" content=")%s(")' % (re.escape(a), re.escape(core)),
                            r'(content=")%s(" %s)' % (re.escape(core), re.escape(a))):
                    s, k = re.subn(pat, lambda mm: mm.group(1) + core + SUF_SRV + mm.group(2), s)
                    n += k
    if n:
        open(path, "w", encoding="utf-8").write(s)
    return n


def _add_service_suffix(path):
    """Ensure " | Помощь специалиста" on <title>, og:title, twitter:title and
    JSON-LD "name"/"headline" fields. Idempotent: returns "OK" when the
    title already carries the suffix."""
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
    core = base[: -len(SUF_SRV)].strip() if base.endswith(SUF_SRV) else base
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
    # also align og/twitter titles that equal the bare title (no suffix yet)
    if core and core != base:
        pat_meta += [
            ('property="og:title" content="%s"' % core, 'property="og:title" content="%s%s"' % (core, SUF_SRV)),
            ('content="%s" property="og:title"' % core, 'content="%s%s" property="og:title"' % (core, SUF_SRV)),
            ('name="twitter:title" content="%s"' % core, 'name="twitter:title" content="%s%s"' % (core, SUF_SRV)),
            ('content="%s" name="twitter:title"' % core, 'content="%s%s" name="twitter:title"' % (core, SUF_SRV)),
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


def _dir_of(rel):
    if rel.endswith("index.html"):
        return rel[: -len("index.html")].rstrip("/")
    return rel


def main():
    n_files = 0
    n_subs = 0
    for root, dirs, files in os.walk("."):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        rel = root.replace("\\", "/")
        if rel == "./uslugi" or rel.startswith("./uslugi/"):
            continue
        for fn in files:
            if not fn.endswith(".html"):
                continue
            k = _strip_suffixes(os.path.join(root, fn))
            if k:
                n_files += 1
                n_subs += k
    print("ARTICLE SUFFIX: stripped %d occurrence(s) in %d file(s) outside uslugi/" % (n_subs, n_files))

    # 2a. Every page under /uslugi/ keeps/gets the service suffix.
    done_u = 0
    changed_u = 0
    for root, dirs, files in os.walk("uslugi"):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for fn in files:
            if not fn.endswith(".html"):
                continue
            p = os.path.join(root, fn)
            k = _unify_legacy_tail(p)
            res = _add_service_suffix(p)
            done_u += 1
            if res not in ("OK", "NO TITLE") or k:
                changed_u += 1
                print("ARTICLE SUFFIX: %s -> %s (legacy tail fixed: %d)" % (p, res, k))
    print("ARTICLE SUFFIX: uslugi ensure pass: %d page(s) checked, %d updated" % (done_u, changed_u))

    # 2b. Explicit COMMERCIAL pages (safety net, includes blog/3d and homepage).
    done = 0
    for rel_path in sorted(COMMERCIAL):
        if not os.path.isfile(rel_path):
            print("ARTICLE SUFFIX: COMMERCIAL PAGE MISSING: %s" % rel_path)
            continue
        res = _add_service_suffix(rel_path)
        done += 1
        print("ARTICLE SUFFIX: %s -> %s" % (rel_path, res))
    print("ARTICLE SUFFIX: service suffix processed %d/%d commercial page(s)" % (done, len(COMMERCIAL)))

    # 2c. Rule pass: any other root-level page outside /blog/ that is not in
    # KEEP_CLEAN is treated as a service page and gets the suffix. New
    # informational pages must live in /blog/ or be added to KEEP_CLEAN.
    done_r = 0
    changed_r = 0
    for root, dirs, files in os.walk("."):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for fn in files:
            if not fn.endswith(".html"):
                continue
            full = os.path.join(root, fn)
            rel = os.path.relpath(full).replace("\\", "/")
            parts = rel.split("/")
            if parts[0] in ("uslugi", "blog"):
                continue
            if len(parts) > 2:
                continue
            if rel in COMMERCIAL:
                continue
            if _dir_of(rel) in KEEP_CLEAN:
                continue
            res = _add_service_suffix(full)
            done_r += 1
            if res not in ("OK", "NO TITLE"):
                changed_r += 1
                print("ARTICLE SUFFIX: %s -> %s" % (rel, res))
    print("ARTICLE SUFFIX: root rule pass: %d page(s) checked, %d updated" % (done_r, changed_r))


main()
