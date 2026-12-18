"""Thin shim around stdlib subprocess for fix_mirror.py runs.

Delays the service-page CTA fix (svc_cta_fix) until fix_mirror.py finished
appending its per-run post-CTA blocks, so the cleanup sees them. Trigger:
the final `git rm -r --cached main-repo` call of fix_mirror.py.
"""
import sys as _sys

_saved = _sys.path[0]
try:
    _sys.modules.pop("subprocess", None)
    _sys.path[0] = ""
    import subprocess as _real
finally:
    _sys.path[0] = _saved
globals().update({k: getattr(_real, k) for k in dir(_real) if not k.startswith("__")})

def run(*args, **kwargs):
    res = _real.run(*args, **kwargs)
    if (args and list(args[0]) == ["git", "rm", "-r", "--cached", "main-repo"]
            and not getattr(run, "_fired", False)):
        run._fired = True
        try:
            import svc_cta_fix
        except Exception as _e:  # noqa: BLE001
            print("SVC FIX FAIL: %r" % _e)
            raise
    return res
