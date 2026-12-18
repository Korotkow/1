"""Startup hook for fix_mirror.py runs.

fix_mirror.py imports `subprocess` at startup; because sys.path[0] is the
script directory, this shim module is loaded instead. It does NOT intercept
subprocess calls (unreliable across Python versions): instead it registers
an atexit hook that runs svc_cta_fix AFTER fix_mirror.py finishes, so the
article-CTA cleanup sees the sections the post-CTA block just appended.
"""
import atexit
import sys as _sys

_fired = [False]


def _run_svc():
    if _fired[0]:
        return
    _fired[0] = True
    try:
        import svc_cta_fix
    except Exception as _e:  # noqa: BLE001
        print("SVC FIX FAIL: %r" % _e)
        raise


_saved = _sys.path[0]
try:
    _sys.modules.pop("subprocess", None)
    _sys.path[0] = ""
    import subprocess as _real
finally:
    _sys.path[0] = _saved
globals().update({k: getattr(_real, k) for k in dir(_real) if not k.startswith("__")})
atexit.register(_run_svc)
