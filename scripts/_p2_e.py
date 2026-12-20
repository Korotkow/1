# p2 restore part E (20.12): mobile header phone next to the burger
# v3 (14:2x): no inline display:none — inline style beats @media CSS and kept
# the button hidden on mobile. Hiding now lives only in the CSS class.
import glob as _p2_glob

TEL_HTML = ('<a class="ipk-header-tel" href="tel:+79641519362" '
            'aria-label="Позвонить: +7-964-151-93-62">+7-964-151-93-62</a>')
NAV_ANCHOR = '<nav class="is-responsive items-justified-right'
NAV_ALT = '<nav class="items-justified-right'
STYLE_TAG = ('<style id="ipk-header-tel-css">'
             '.ipk-header-tel{display:none}'
             '@media (max-width:782px){'
             '.ipk-header-tel{display:inline-flex;align-items:center;margin-left:auto;margin-right:10px;'
             'padding:7px 12px;border:1px solid #d7e0e9;border-radius:10px;background:rgba(255,255,255,.94);'
             'color:#33455c;font-weight:600;font-size:14px;text-decoration:none;white-space:nowrap}'
             '.ipk-header-tel:hover{color:#0f7fbf;border-color:#b9c9d9}'
             '}</style>')
# fix previously inserted buttons that carry the inline style
_BAD_ATTR = ('tel:+79641519362" style="display:none" aria-label',)

_tel_ins = _tel_fix = _tel_skip = _tel_none = _st_ins = _st_skip = 0
for _f in _p2_glob.glob('**/*.html', recursive=True):
    if not os.path.isfile(_f):
        continue
    with open(_f, encoding='utf-8', errors='replace') as _fh:
        _s = _fh.read()
    _ch = False
    if STYLE_TAG not in _s and '</head>' in _s:
        _s = _s.replace('</head>', STYLE_TAG + '</head>', 1)
        _ch = True
        _st_ins += 1
    elif STYLE_TAG in _s:
        _st_skip += 1
    if 'ipk-header-tel' in _s:
        _s2 = _s.replace(_BAD_ATTR[0], 'tel:+79641519362" aria-label')
        if _s2 != _s:
            _s = _s2
            _ch = True
            _tel_fix += 1
    if TEL_HTML not in _s:
        if NAV_ANCHOR in _s:
            _s = _s.replace(NAV_ANCHOR, TEL_HTML + NAV_ANCHOR, 1)
            _tel_ins += 1
        elif NAV_ALT in _s:
            _s = _s.replace(NAV_ALT, TEL_HTML + NAV_ALT, 1)
            _tel_ins += 1
        else:
            _tel_none += 1
    else:
        _tel_skip += 1
    if _ch:
        with open(_f, 'w', encoding='utf-8') as _fh:
            _fh.write(_s)
print('HEADER TEL: inserted %d, inline-style fixed %d (skip %d, no-anchor %d), styles %d (skip %d)' % (_tel_ins, _tel_fix, _tel_skip, _tel_none, _st_ins, _st_skip))
