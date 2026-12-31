"""J-4657 step 2: stem -> token-id sets for the Witness seat's tokenizer. Tokenizer only, no inference.
Reads the wonder log read-only.

Stems = every word the J-3965 avoid line actually named (`avoid_terms` in the log), plus the --top stems
found in the most wonders (question scaffolding such as "cause"/"exactly" left out: it is not a topic).
Surface forms = bare and plural of each, plus forms seen in wonders that fold to the stem; each form is
tried bare, capitalised, and with a leading space. Only single-token variants go into `ids`: biasing the
first piece of a multi-token word would also push down unrelated words, so those are listed, not biased.

The seat is deepseek-r1:7b, which the Nascence box does not hold (only 8b, a different tokenizer). Pass
--gguf <the 7b blob> for the exact ids, or --tokenizer-json <Qwen2.5-7B tokenizer.json> as a proxy (the
7b distill is built on that model). A proxy map must be re-checked by the lab's first probe.

    python scripts/lab_j4657_token_map.py --log C:/Nascence/data/lane2_would_ask.jsonl \\
        --tokenizer-json <path> --out docs/lab/J-4657_data/token_map.json
"""
import argparse
import collections
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


_SCAFFOLD = frozenset(("caus", "cause", "exact", "exactly"))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--log", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--top", type=int, default=20)
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--gguf")
    src.add_argument("--tokenizer-json")
    a = ap.parse_args()
    from core.lane2 import _wonder_stems
    rows = []
    with open(a.log, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            try:
                rows.append(json.loads(line))
            except ValueError:
                pass
    stems = collections.Counter(t for r in rows for t in (r.get("avoid_terms") or []))
    used = collections.Counter(s for r in rows for s in _wonder_stems(str(r.get("wonder") or ""))
                               if s not in _SCAFFOLD)
    wanted = list(stems) + [s for s, _ in sorted(used.items(), key=lambda t: (-t[1], t[0]))[:a.top]
                            if s not in stems]
    seen = collections.defaultdict(set)
    for r in rows:
        for w in re.findall(r"[a-z]+", str(r.get("wonder") or "").lower()):
            for s in _wonder_stems(w):
                if s in wanted:
                    seen[s].add(w)

    if a.gguf:
        os.environ["CUDA_VISIBLE_DEVICES"] = "-1"
        from llama_cpp import Llama
        llm = Llama(model_path=a.gguf, vocab_only=True, verbose=False)
        source, exact = "gguf:" + Path(a.gguf).name, True

        def encode(v):
            return llm.tokenize(v.encode("utf-8"), add_bos=False, special=False)
    else:
        from tokenizers import Tokenizer
        tok = Tokenizer.from_file(a.tokenizer_json)
        source, exact = "proxy tokenizer.json (Qwen2.5-7B)", False

        def encode(v):
            return tok.encode(v, add_special_tokens=False).ids

    out = {"model": "deepseek-r1:7b", "tokenizer_source": source, "exact_for_seat": exact,
           "log_rows": len(rows), "stems": {}}
    for stem in sorted(wanted, key=lambda s: (-used[s], s)):
        ids, multi = {}, []
        for form in sorted(seen[stem] | {stem, stem + "s"}):
            for v in (form, form.capitalize(), " " + form, " " + form.capitalize()):
                toks = encode(v)
                if len(toks) == 1:
                    ids[v] = toks[0]
                else:
                    multi.append(v)
        out["stems"][stem] = {"times_listed": stems[stem], "wonders_containing": used[stem], "ids": ids, "multi_token": multi}
    Path(a.out).write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(f"rows={len(rows)} stems={len(wanted)} ids={len({i for s in out['stems'].values() for i in s['ids'].values()})}")
    for stem, s in list(out["stems"].items())[:12]:
        print(f"  {stem:12s} wonders={s['wonders_containing']:4d} listed={s['times_listed']:3d} single={len(s['ids'])} multi={len(s['multi_token'])}")
    print("stems with no single-token variant:", [k for k, s in out["stems"].items() if not s["ids"]])


if __name__ == "__main__":
    main()
