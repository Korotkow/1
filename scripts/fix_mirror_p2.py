# shim (20.12): fix_mirror_p2 restored as three idempotent patch parts.
# Monolith (44337 bytes, 39065 chars) could not survive create_or_update_file
# truncation twice; parts are loaded and executed in order.
# Already-applied live steps (AJAX v36, target-vk page, bitrix/tilda publish,
# covers) are omitted as no-ops; patches use post-REN anchors.
import os
_d = os.path.dirname(os.path.abspath(__file__))
_code = ''
for _part in ('_p2_a.py', '_p2_b.py', '_p2_c.py'):
    _f = os.path.join(_d, _part)
    if not os.path.isfile(_f):
        print('P2 shim: MISSING PART: ' + _part)
        continue
    with open(_f, encoding='utf-8') as _fh:
        _code += _fh.read()
exec(compile(_code, os.path.join(_d, 'fix_mirror_p2.py'), 'exec'))
