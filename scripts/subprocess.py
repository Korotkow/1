"""Startup hook for fix_mirror.py runs.

fix_mirror.py imports `subprocess` at startup; because sys.path[0] is the
script directory, this shim module is loaded instead. It does NOT intercept
subprocess calls (unreliable across Python versions): instead it registers
an atexit hook that runs svc_cta_fix AFTER fix_mirror.py finishes, so the
article-CTA cleanup sees the sections the post-CTA block just appended.
The hook restores the process start directory, pins the absolute script
directory captured at import time, and loads svc_cta_fix by explicit file
path (no reliance on sys.path at exit time). Diagnostic prints make the
effective paths visible in the Actions log.
"""
import atexit
import importlib.util
import os
import sys as _sys

_fired = [False]
_here = os.path.dirname(os.path.abspath(__file__))
_root = os.getcwd()


def _run_svc():
    if _fired[0]:
        return
    _fired[0] = True
    try:
        os.chdir(_root)
        print("SVC CTA ROOT: %s" % _root)
        print("SVC CTA HERE: %s" % _here)
        try:
            print("SVC CTA FILES: %s" % sorted(os.listdir(_here))[:15])
        except Exception as _le:  # noqa: BLE001
            print("SVC CTA LISTDIR FAIL: %r" % _le)
        _path = os.path.join(_here, "svc_cta_fix.py")
        if not os.path.exists(_path):
            print("SVC FIX FAIL: missing %s" % _path)
            return
        spec = importlib.util.spec_from_file_location("svc_cta_fix", _path)
        mod = importlib.util.module_from_spec(spec)
        _sys.modules["svc_cta_fix"] = mod
        spec.loader.exec_module(mod)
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
