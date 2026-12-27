# --- p2 dispatcher (restored 20.12) ---
# Parts live next to this file and execute in the same globals as fix_mirror.py
# (os, re, html_files are available there). Part order:
#   _p2_a.py - category + homepage patches (post-REN anchors, AJAX, target-vk)
#   _p2_b.py - catalog index patches (kicker/desc/top-ul)
#   _p2_c.py - catalog full list verification (no replacements)
#   _p2_d.py - covers fetch from Yandex Disk + og:image one-shot (moved here 20.12)
#   _p2_e.py - mobile header phone (next to burger, <=782px)
#   _p2_f.py - NAV item «Акции» on all pages (20.12)
#   _p2_g.py - RuDesktop download links on remote-help pages (25.12)
#   _p2_h.py - FormSubmit alias endpoint for the contact form (27.12)
import os as _p2_os
_d = os.path.dirname(os.path.abspath(__file__))
for _part in ("_p2_a.py", "_p2_b.py", "_p2_c.py", "_p2_d.py", "_p2_e.py", "_p2_f.py", "_p2_g.py", "_p2_h.py"):
    _pf = os.path.join(_d, _part)
    if not os.path.isfile(_pf):
        print("P2 PART MISSING:", _part)
        continue
    print("--- P2 part:", _part)
    exec(compile(open(_pf, encoding="utf-8").read(), _pf, "exec"))
