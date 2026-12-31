"""Old-name volumes (.jsondu journals, .jducol column files, old header key) still read after the DuX1 rename (D-1117)."""
import os
import shutil

from common import C, J, tmpdir
import colfile
import validate as V

OLD_LAB = os.path.join(C.REPO, "docs", "lab", "jsondu_phase0", "volumes")      # C.REPO honours DUX1_REPO


def run(t):
    if not os.path.exists(os.path.join(OLD_LAB, "manifest.json")):
        t.ok("oldname.old_lab_volumes_present", False, "docs/lab/jsondu_phase0/volumes missing; kept on purpose until the rebuild is verified")
        return
    tmp = tmpdir()
    for f in os.listdir(OLD_LAB):
        if f.endswith((J.OLD_EXT, ".jducol")) or f == J.MANIFEST:
            shutil.copy2(os.path.join(OLD_LAB, f), os.path.join(tmp, f))
    names = J.volume_names(tmp)
    t.ok("oldname.volumes_listed", len(names) >= 8 and J.volume_path(tmp, "world").endswith(J.OLD_EXT),
         "%d old-name volumes found, world resolves to %s" % (len(names), os.path.basename(J.volume_path(tmp, "world"))))
    rep = V.validate_dir(tmp)
    t.ok("oldname.validates", rep.ok, "old header key accepted; %d error(s)" % len(rep.errors))
    view = J.load_view(tmp)
    t.ok("oldname.view_loads", not view.issues and len(view.by_type("OBJECT")) > 0,
         "%d view issue(s), %d OBJECT records" % (len(view.issues), len(view.by_type("OBJECT"))))
    with open(os.path.join(tmp, "tuples_sample.jducol"), "rb") as f:
        data = f.read()
    rows = colfile.decode(data)
    t.ok("oldname.column_file_reads", data.startswith(colfile.OLD_MAGIC) and len(rows) > 0,
         "old magic accepted, %d rows decoded" % len(rows))
