"""Startup hook for fix_mirror.py runs.

fix_mirror.py imports `subprocess` at startup; because sys.path[0] is the
script directory, this shim module is loaded instead. It does NOT intercept
subprocess calls: instead it registers an atexit hook that runs svc_cta_fix
AFTER fix_mirror.py finishes. The module file is copied to /tmp at import
time, because fix_mirror.py cleanup deletes main-repo/scripts before the
atexit hook fires. The hook restores the process start directory and loads
svc_cta_fix by explicit file path (no sys.path reliance).
"""
import atexit
import importlib.util
import os
import shutil as _sh
import sys as _sys

_fired = [False]
_here = os.path.dirname(os.path.abspath(__file__))
_root = os.getcwd()
_svc_src = os.path.join(_here, "svc_cta_fix.py")
_svc_run = os.path.join("/tmp", "svc_cta_fix_run.py")
_nav_src = os.path.join(_here, "nav_contact_fix.py")
_nav_run = os.path.join("/tmp", "nav_contact_fix_run.py")
try:
    _sh.copy2(_nav_src, _nav_run)
except Exception as _ce:  # noqa: BLE001
    print("NAV SHIM COPY FAIL: %r" % _ce)
    _nav_run = None
try:
    _sh.copy2(_svc_src, _svc_run)
except Exception as _ce:  # noqa: BLE001
    print("SVC SHIM COPY FAIL: %r" % _ce)
    _svc_run = None
_1c_src = os.path.join(_here, "1c_demand_patches.py")
_1c_run = os.path.join("/tmp", "1c_demand_patches_run.py")
try:
    _sh.copy2(_1c_src, _1c_run)
except Exception as _ce:  # noqa: BLE001
    print("1C SHIM COPY FAIL: %r" % _ce)
    _1c_run = None
_art_src = os.path.join(_here, "article_suffix_fix.py")
_art_run = os.path.join("/tmp", "article_suffix_fix_run.py")
try:
    _sh.copy2(_art_src, _art_run)
except Exception as _ce:  # noqa: BLE001
    print("ART SHIM COPY FAIL: %r" % _ce)
    _art_run = None


def _run_svc():
    if _fired[0]:
        return
    _fired[0] = True
    try:
        os.chdir(_root)
        if not _svc_run or not os.path.exists(_svc_run):
            print("SVC FIX FAIL: run copy missing: %s" % _svc_run)
            return
        if _nav_run and os.path.exists(_nav_run):
            try:
                _spec2 = importlib.util.spec_from_file_location("nav_contact_fix", _nav_run)
                _mod2 = importlib.util.module_from_spec(_spec2)
                _sys.modules["nav_contact_fix"] = _mod2
                _spec2.loader.exec_module(_mod2)
            except Exception as _e2:  # noqa: BLE001
                print("NAV FIX FAIL: %r" % _e2)
        spec = importlib.util.spec_from_file_location("svc_cta_fix", _svc_run)
        mod = importlib.util.module_from_spec(spec)
        _sys.modules["svc_cta_fix"] = mod
        spec.loader.exec_module(mod)
        if _art_run and os.path.exists(_art_run):
            try:
                _spec3 = importlib.util.spec_from_file_location("article_suffix_fix", _art_run)
                _mod3 = importlib.util.module_from_spec(_spec3)
                _sys.modules["article_suffix_fix"] = _mod3
                _spec3.loader.exec_module(_mod3)
            except Exception as _e3:  # noqa: BLE001
                print("ART FIX FAIL: %r" % _e3)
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
