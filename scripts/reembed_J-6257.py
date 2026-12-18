"""J-6257 / F-7329: re-embed stored vectors that were made from only the first 128 tokens of their text.

A row is replaced only when its stored vector is PROVEN to be the cut encoding of the text this script rebuilds for it
(cosine > 0.999) and that text is longer than the embedder window. Anything else is left alone and counted. Backs the DB
up first. Run only with Du down.

    python scripts/reembed_J-6257.py            (dry run: counts only, no writes)
    python scripts/reembed_J-6257.py --write
"""
import json
import sqlite3
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.stdout.reconfigure(encoding="utf-8")

from core.memory import store as S  # noqa: E402

DB = ROOT / "data" / "memory" / "nascence.db"
BACKUP = DB.with_name("nascence_pre_wholeembed_20261216.db")
CHUNK = 512
MANIFEST = ROOT / "data" / "reembed_J-6257_manifest.jsonl"

TABLES = [  # table, id column, [candidate source texts]
    ("memory_fragments", "fragment_id", [lambda r: r["content"]]),
    ("shadow_events", "event_id", [lambda r: r["rejected_draft"]]),
    ("light_events", "event_id", [lambda r: r["integrated_content"]]),
    ("procedural_skills", "skill_id", [lambda r: r["trigger_summary"]]),
    ("memory_epochs", "epoch_id", [lambda r: f"{r['mood']}. {r['impression']}"]),
    ("memory_themes", "theme_id", [lambda r: f"{r['theme_name']}. {r['current_stance']}", lambda r: r["current_stance"]]),
    ("symbol_tablets", "tablet_id", [lambda r: f"{r['symbol']}: {r['tablet']}"]),
]


def du_is_down() -> bool:
    with open(ROOT / "data" / "nascence.log", "rb") as f:
        f.seek(0, 2)
        f.seek(max(0, f.tell() - 4000))
        lines = f.read().decode("utf-8", "replace").strip().splitlines()
    return bool(lines) and "Nascence shutting down" in lines[-1]


def main(write: bool) -> None:
    if write and not du_is_down():
        sys.exit("Du is not down; not writing.")
    model = S._get_model()
    limit = int(model.max_seq_length)
    conn = sqlite3.connect(str(DB), timeout=60)
    conn.row_factory = sqlite3.Row
    if write and not BACKUP.exists():
        b = sqlite3.connect(str(BACKUP))
        conn.backup(b)
        b.close()
        print("backup:", BACKUP)
    changed_epochs = set()
    for table, idcol, textfns in TABLES:
        t0 = time.time()
        ids = [r[0] for r in conn.execute(f"SELECT {idcol} FROM {table} WHERE embedding IS NOT NULL")]
        short = replaced = other = 0
        for i in range(0, len(ids), CHUNK):
            part = ids[i:i + CHUNK]
            rows = conn.execute(f"SELECT * FROM {table} WHERE {idcol} IN ({','.join('?' * len(part))})", part).fetchall()
            todo = []   # (row, [long candidate texts])
            for r in rows:
                texts = [t for t in (fn(r) for fn in textfns) if t and t.strip()
                         and len(model.tokenizer(t, verbose=False)["input_ids"]) > limit]
                if texts:
                    todo.append((r, texts))
                else:
                    short += 1
            if not todo:
                continue
            flat = [t for _, texts in todo for t in texts]
            cut = model.encode(flat, normalize_embeddings=True, show_progress_bar=False, batch_size=64)
            k, proven = 0, []
            for r, texts in todo:
                stored = np.frombuffer(r["embedding"], dtype=np.float32)
                match = None
                for t in texts:
                    if match is None and stored.shape == cut[k].shape and float(stored @ cut[k]) > 0.999:
                        match = t
                    k += 1
                if match is None:
                    other += 1
                else:
                    proven.append((r[idcol], match))
            replaced += len(proven)
            if write and proven:
                with open(MANIFEST, "a", encoding="utf-8") as mf:   # which rows changed; old vectors are in BACKUP
                    mf.write(json.dumps({"table": table, "ids": [i_ for i_, _ in proven],
                                         "embed_version": "minilm-l12-v2/whole-window-mean-1"}) + "\n")
            if write and proven:
                new = S._encode_whole(model, [t for _, t in proven])
                conn.executemany(f"UPDATE {table} SET embedding=? WHERE {idcol}=?",
                                 [(S._vec_to_blob(v), _id) for (_id, _), v in zip(proven, new)])
                conn.commit()
                if table == "memory_epochs":
                    changed_epochs.update(_id for _id, _ in proven)
            if (i // CHUNK) % 40 == 0:
                print(f"  {table}: {i + len(part)}/{len(ids)} replaced={replaced} {time.time() - t0:.0f}s", flush=True)
        print(f"{table}: vectors={len(ids)} fit_or_blank={short} {'replaced' if write else 'would_replace'}={replaced} "
              f"long_but_not_the_cut_of_this_text={other} {time.time() - t0:.0f}s", flush=True)

    if write and changed_epochs:
        vec = {r[0]: np.frombuffer(r[1], dtype=np.float32) for r in
               conn.execute("SELECT epoch_id, embedding FROM memory_epochs WHERE embedding IS NOT NULL")}
        n = 0
        for r in conn.execute("SELECT theme_id, member_epoch_ids FROM memory_themes").fetchall():
            ids = json.loads(r["member_epoch_ids"] or "[]")
            members = [vec[i] for i in ids if i in vec]
            if members and changed_epochs.intersection(ids):
                conn.execute("UPDATE memory_themes SET centroid=? WHERE theme_id=?",
                             (S._vec_to_blob(np.mean(np.stack(members), axis=0)), r["theme_id"]))
                n += 1
        conn.commit()
        print("theme centroids recomputed:", n)
    conn.close()


if __name__ == "__main__":
    main("--write" in sys.argv)
