# p2 restore part D (20.12): covers fetch + og:image one-shot (was inline in fix_mirror_p2.py)
# --- part 2 executed in the same globals (kept small for API pushes) ---
# Covers from main-repo/scripts/covers.json: fetch from Yandex Disk via the
# public download API (no token needed), idempotent (existing files skipped),
# then insert og:image on the new service pages that reference these covers.
import json as _p2_json
import urllib.request as _p2_urllib
import urllib.parse as _p2_parse

_covers_path = os.path.join("main-repo", "scripts", "covers.json")
if os.path.isfile(_covers_path):
    with open(_covers_path, encoding="utf-8") as _fh:
        _covers = _p2_json.load(_fh).get("covers", [])
    _cov_new = _cov_skip = _cov_fail = 0
    for _c in _covers:
        _t = (_c.get("target") or "").strip()
        _u = (_c.get("public_url") or "").strip()
        if not _t or not _u:
            continue
        _dst = os.path.join(_t)
        if os.path.isfile(_dst):
            _cov_skip += 1
            continue
        try:
            _api = ("https://cloud-api.yandex.net/v1/disk/public/resources/download"
                    "?public_key=" + _p2_parse.quote(_u, safe=""))
            _href = _p2_json.loads(_p2_urllib.urlopen(_api).read())["href"]
            _data = _p2_urllib.urlopen(_href).read()
            _dd = os.path.dirname(_dst)
            if _dd:
                os.makedirs(_dd, exist_ok=True)
            with open(_dst, "wb") as _ofh:
                _ofh.write(_data)
            print("COVER fetched: %s (%d bytes)" % (_t, len(_data)))
            _cov_new += 1
        except Exception as _exc:
            print("COVER FAIL: %s %s" % (_t, _exc))
            _cov_fail += 1
    print("COVERS fetched: %d (skipped: %d, fail: %d)" % (_cov_new, _cov_skip, _cov_fail))
else:
    print("COVERS: main-repo/scripts/covers.json not found, skipped")

# --- og:image for the new service pages (one-shot, idempotent) ---
# Insert <meta property="og:image" content="https://ipkorotkov.online/covers/<file>">
# right after the og:url meta tag. Skip if the tag already exists or if the
# cover file is not present in the checkout (avoid dead og:image).
_OG_TARGETS = {
    "uslugi/kompyuternaya-pomoshch/udalyonnoe-podklyuchenie-rudesktop/index.html":
        "cover-udalyonnoe-podklyuchenie-rudesktop.webp",
    "uslugi/kompyuternaya-pomoshch/ustanovka-antivirusa-chistka-ot-virusov/index.html":
        "cover-ustanovka-antivirusa-chistka-ot-virusov.webp",
}
import re as _p2_re
_OG_URL_RE = _p2_re.compile(
    r'''<meta\s+property=["']og:url["']\s+content=["'][^"']+["']\s*/?>''',
    _p2_re.IGNORECASE,
)
_OG_IMG_RE = _p2_re.compile(r'''<meta\s+property=["']og:image["']''', _p2_re.IGNORECASE)
_og_added = _og_skipped = _og_fail = 0
for _path, _fname in _OG_TARGETS.items():
    if not os.path.isfile(_path):
        print("OG SKIP (missing page):", _path)
        _og_fail += 1
        continue
    if not os.path.isfile(os.path.join("covers", _fname)):
        print("OG SKIP (cover file absent):", _fname)
        _og_fail += 1
        continue
    with open(_path, encoding="utf-8") as _fh:
        _s = _fh.read()
    if _OG_IMG_RE.search(_s):
        _og_skipped += 1
        continue
    _m = _OG_URL_RE.search(_s)
    if not _m:
        print("OG FAIL (og:url anchor missing):", _path)
        _og_fail += 1
        continue
    _tag = '<meta property="og:image" content="https://ipkorotkov.online/covers/%s">' % _fname
    _pos = _m.end()
    _s = _s[:_pos] + "\n\t" + _tag + _s[_pos:]
    with open(_path, "w", encoding="utf-8") as _fh:
        _fh.write(_s)
    print("OG IMAGE added:", _path)
    _og_added += 1
print("OG IMAGE: added %d (skipped %d, fail %d)" % (_og_added, _og_skipped, _og_fail))
