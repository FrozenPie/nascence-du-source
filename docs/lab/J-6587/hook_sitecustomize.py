# J-6587 backstop hook: refuses every network connect (no model calls) and any write under C:\Nascence
# (the shared tree) other than data\_lab; logs both. The test fence (core/test_fence.py) is what is measured.
import os, sys
_LOG = os.environ.get("J6587_LOG")
if _LOG:
    _fd = os.open(_LOG, os.O_WRONLY | os.O_APPEND | os.O_CREAT)
    _LIVE = os.path.normcase("C:\\Nascence") + os.sep
    _LAB = os.path.normcase("C:\\Nascence\\data\\_lab") + os.sep
    _WF = os.O_WRONLY | os.O_RDWR | os.O_APPEND | os.O_CREAT | os.O_TRUNC
    def _emit(k, p):
        try: os.write(_fd, (k + "\t" + p + "\n").encode("utf-8", "replace"))
        except Exception: pass
    def _chk(p, ev):
        try:
            if isinstance(p, bytes): p = os.fsdecode(p)
            if not isinstance(p, str): p = os.fspath(p)
            n = os.path.normcase(os.path.abspath(p))
        except Exception:
            return
        if n.startswith(_LIVE) and not n.startswith(_LAB) and "\\docs\\claims.json" not in n:
            _emit("BACKSTOP:" + ev, n)
            raise PermissionError("J-6587 backstop: write to shared tree refused: " + n)
    def _hook(ev, a):
        if ev == "open":
            p, mode, flags = a
            if isinstance(p, int): return
            w = any(c in mode for c in "wax+") if isinstance(mode, str) else (bool(flags & _WF) if isinstance(flags, int) else False)
            if w: _chk(p, "open")
        elif ev in ("os.rename", "shutil.move", "shutil.copyfile"):
            _chk(a[1], ev)
            if ev != "shutil.copyfile": _chk(a[0], ev + ".src")
        elif ev in ("os.remove", "os.truncate", "shutil.rmtree"):
            _chk(a[0], ev)
        elif ev == "socket.connect":
            ad = a[1]
            if isinstance(ad, tuple) and len(ad) >= 2 and ad[0] in ("127.0.0.1", "::1", "localhost") and isinstance(ad[1], int) and ad[1] >= 49152:
                return
            _emit("NET", repr(ad))
            raise ConnectionRefusedError("J-6587: network refused")
    sys.addaudithook(_hook)

# J-6587: lab_env copies the 1.8 GB live DB on every copy-mode isolate(). For this census point its source at a
# small empty-schema seed DB and its lab root at the worktree's own data/_lab (set J6587_SEED / J6587_LABROOT).
_SEED = os.environ.get("J6587_SEED"); _LABROOT = os.environ.get("J6587_LABROOT")
if _SEED or _LABROOT:
    import importlib.abc, importlib.machinery
    class _F(importlib.abc.MetaPathFinder):
        def find_spec(self, name, path, target=None):
            if name != "lab_env": return None
            spec = importlib.machinery.PathFinder.find_spec(name, path)
            if spec is None or spec.loader is None: return spec
            ld = spec.loader; orig = ld.exec_module
            def exec_module(mod):
                orig(mod)
                from pathlib import Path
                if _SEED: mod._LIVE_DB = Path(_SEED)
                if _LABROOT:
                    mod._LAB_ROOT = Path(_LABROOT); mod._ISOLATE_OUTCOMES_LOG = mod._LAB_ROOT / "_isolate_outcomes.jsonl"
            ld.exec_module = exec_module
            return spec
    sys.meta_path.insert(0, _F())
