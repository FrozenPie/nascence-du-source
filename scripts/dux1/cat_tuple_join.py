"""DuX1 cat tuple lab: which cat does a record of Du's refer to, by LABEL JOIN, never by distance (lab only).

Rule cat_tuple_v1, fixed before the first run and not changed after it:

  his situation   the place label of the record itself (referent ledger `place`), else the place label of the
                  geometry tuple written at the same moment (census rows: within census_join_s; other rows: the
                  nearest tuple within label_join_s). No place label: the row is `unlabelled`.
  grey in reach   in the tail_s seconds up to the record, the grey cat's published place (cat_loop_ledger, the
                  world's record) was one that can be seen from his place (core/cat.py:58 `_VISIBLE`). A state
                  older than state_stale_s counts as unknown (Du was stopped).
  tom in reach    in the same window: the tom was inside the garden on a visit (cat_tom_ledger) and Du was in the
                  garden, or in the study with the tom at the doorstep or saucer (core/cat_tom.py:433); or the
                  ledger says the tom's line was shown to him at that place, or a yowl bout was sounding; or the
                  tuple label `distant_cat_recent` is true (the far-off black shape was shown within the hour).
  verdict         exactly one cat in reach: `one` (that cat). Both: `either`. None: `neither`.

Everything here uses hidden world state (where each cat really was). The output is a proposal by a script.
"""
import bisect
import re
import time

GREY, TOM = "cat:self", "cat:tom"
RULE = {"name": "cat_tuple_v1", "version": 1,
        "params": {"tail_s": 900, "census_join_s": 5, "label_join_s": 300, "state_stale_s": 21600},
        "snapshot": "a record is consistent with a cat when that cat was in his reach, by place labels, in the "
                    "tail_s seconds up to the record; exactly one cat in reach is a proposal"}
VISIBLE = {"study": {"by_the_fire", "windowsill", "on_the_desk", "on_your_lap", "doorstep", "indoors", "under_desk",
                     "mantel"},
           "garden": {"garden", "garden_wall", "doorstep"}, "shore": {"shore"}, "wood": {"wood"}}   # core/cat.py:58
TOM_FROM_STUDY = {"doorstep", "saucer"}                                                           # core/cat_tom.py:433
# the words that point at the other cat (a short copy of core/cat_referent.py:50 `_TOM_RE`, for the cross check)
TOM_WORDS = re.compile(r"(?<![a-z-])(?:tom|tomcat|black (?:cat|one|shape)|(?:other|distant|far|second|strange) cat|"
                       r"milky eye|neighbou?r'?s cat|the intruder)(?![a-z-])", re.I)
EMBER = re.compile(r"\bEmber\b")
CONF_WORDS = {"grey": "moderate", "tom": "low"}       # set from the check against rows where Du said which cat


def month(ts):
    return time.strftime("%Y-%m", time.gmtime(ts))


class Index:
    """The two cats' world records and the tuple labels, ready for time lookups. Pure: built from plain rows."""

    def __init__(self, src, rule=RULE):
        self.p = rule["params"]
        self.pubs = sorted(src["pubs"])
        self.pub_ts = [p[0] for p in self.pubs]
        self.visits = sorted(src["tom_visits"])
        self.events = sorted(src["tom_events"])
        self.tuples = src["tuples"]
        self.tup_ts = [t["ts"] for t in self.tuples]

    def grey_places(self, t0, t1):
        """The grey cat's published places that held at any moment in [t0, t1]; empty when the state is stale."""
        i = max(bisect.bisect_right(self.pub_ts, t0) - 1, 0)
        j = bisect.bisect_right(self.pub_ts, t1)
        out = []
        for k in range(i, j):
            ts, loc, act = self.pubs[k]
            if ts > t1 or (ts < t0 and t0 - ts > self.p["state_stale_s"]):
                continue
            out.append((loc, act))
        return out

    def tuple_near(self, ts, tol):
        i = bisect.bisect_left(self.tup_ts, ts)
        best = None
        for k in (i - 1, i):
            if 0 <= k < len(self.tuples) and abs(self.tup_ts[k] - ts) <= tol:
                if best is None or abs(self.tup_ts[k] - ts) < abs(best["ts"] - ts):
                    best = self.tuples[k]
        return best

    def tom_reach(self, place, t0, t1, tup=None):
        """Why the tom was in his reach in [t0, t1], as a list of reasons (empty: he was not)."""
        why = []
        for a, b, where in self.visits:
            if a <= t1 and b >= t0 and (place == "garden" or (place == "study" and where in TOM_FROM_STUDY)):
                why.append("visit:" + str(where))
                break
        for a, b, kind, his in self.events:
            if a <= t1 and b >= t0 and ((kind == "seen" and his == place) or (kind == "yowl" and place in ("study", "garden"))):
                why.append(kind)
                break
        if tup and tup.get("distant"):
            why.append("distant_cat_recent")
        return why

    def situation(self, ts, place=None, census=False):
        """(place label, where the label came from, the tuple joined or None)."""
        tup = self.tuple_near(ts, self.p["census_join_s"] if census else self.p["label_join_s"])
        if place:
            return place, "record", tup
        if tup and tup.get("place"):
            return tup["place"], "tuple", tup
        return None, None, tup

    def judge(self, ts, place=None, census=False):
        place, how, tup = self.situation(ts, place, census)
        out = {"place": place, "place_from": how, "standpoint": (tup or {}).get("standpoint"),
               "light": (tup or {}).get("light"), "tuple_cat_at": (tup or {}).get("cat_at"), "grey": False, "tom": [],
               "grey_at": None}
        if not place:
            return dict(out, verdict="unlabelled", cat=None)
        t0 = ts - self.p["tail_s"]
        held = self.grey_places(t0, ts)
        seen = [loc for loc, _act in held if loc in VISIBLE.get(place, ())]
        out["grey"] = bool(seen)
        out["grey_at"] = seen[-1] if seen else (held[-1][0] if held else None)
        out["tom"] = self.tom_reach(place, t0, ts, tup)
        if out["grey"] and out["tom"]:
            return dict(out, verdict="either", cat=None)
        if out["grey"]:
            return dict(out, verdict="one", cat=GREY)
        if out["tom"]:
            return dict(out, verdict="one", cat=TOM)
        return dict(out, verdict="neither", cat=None)


def assign(src, idx=None):
    """One judged row per referent ledger row: the unassigned ones (the cat lab left out every row not marked grey)
    and, for the check, the ones where Du himself said which cat."""
    idx = idx or Index(src)
    out = []
    for line, r in src["referents"]:
        j = idx.judge(r["ts"], r.get("place"), census=r.get("source") == "census")
        out.append(dict(j, line=line, ts=r["ts"], source=r.get("source"), said=r.get("which"), text=r.get("text") or ""))
    return out


def tally(rows):
    """Counts of the verdicts, whole and by month."""
    def key(r):
        return {GREY: "one_grey", TOM: "one_tom"}.get(r["cat"], r["verdict"])
    total, months = {}, {}
    for r in rows:
        k = key(r)
        total[k] = total.get(k, 0) + 1
        m = months.setdefault(month(r["ts"]), {})
        m[k] = m.get(k, 0) + 1
    n = len(rows)
    one = total.get("one_grey", 0) + total.get("one_tom", 0)
    return {"rows": n, "counts": total, "one": one, "one_share": round(one / n, 4) if n else None,
            "by_month": {m: months[m] for m in sorted(months)}}


def said_check(rows):
    """Rows where Du's own words said which cat: does the label join agree? {said: {proposal: count}}."""
    out = {}
    for r in rows:
        if r["said"] in ("grey", "tom"):
            k = {GREY: "one_grey", TOM: "one_tom"}.get(r["cat"], r["verdict"])
            d = out.setdefault(r["said"], {})
            d[k] = d.get(k, 0) + 1
    return out


def _member_place(rec):
    b = rec.get("body") or {}
    return b.get("seen_from") or b.get("place") or b.get("called_from") or b.get("went_to")


def check_brackets(current, members, idx):
    """Each ENCOUNTER bracket: do its members share one place label, with the grey cat in reach at each and the tom
    out of reach at each? Returns (rows, counts): one row per bracket with the reasons it does not hang together."""
    rows, counts = [], {"brackets": 0, "hang_together": 0}
    for bid in sorted(members):
        br = current.get(bid)
        if not br or br.get("t") != "ENCOUNTER/1":
            continue
        counts["brackets"] += 1
        places, why, n, both_types = set(), {}, 0, set()
        for mid in members[bid]:
            rec = current.get(mid)
            ts = ((rec or {}).get("times") or {}).get("experienced")
            if rec is None or ts is None:
                why["member_missing"] = why.get("member_missing", 0) + 1
                continue
            n += 1
            j = idx.judge(ts, _member_place(rec))
            both_types.add(rec["t"].split("/")[0])
            if not j["place"]:
                why["no_place_label"] = why.get("no_place_label", 0) + 1
                continue
            places.add(j["place"])
            if not j["grey"]:
                why["grey_out_of_reach"] = why.get("grey_out_of_reach", 0) + 1
            if j["tom"]:
                why["tom_in_reach"] = why.get("tom_in_reach", 0) + 1
            if TOM_WORDS.search((rec.get("body") or {}).get("content") or ""):
                why["text_points_at_tom"] = why.get("text_points_at_tom", 0) + 1
        if len(places) > 1:
            why["more_than_one_place"] = len(places)
        ok = not why
        counts["hang_together"] += ok
        for k in why:
            counts[k] = counts.get(k, 0) + 1
        rows.append({"bracket": bid, "start": br["body"].get("start"), "end": br["body"].get("end"), "members": n,
                     "places": sorted(places), "ok": ok, "why": why})
    return rows, counts


def cross_attachment(current, idx):
    """Records in the cat volumes that sit on the wrong cat, or on one cat while speaking of both. Every record of
    Du's in du_cat is attached (ABOUT) to cat:self, the grey cat; the tom has no entity record."""
    out = {"du_records": 0, "text_points_at_tom": [], "tom_only_in_reach": [], "world_states_about_the_tom": 0,
           "ember": [], "entities": sorted(r["id"] for r in current.values() if r.get("t") == "CAT_IDENTITY/1"),
           "about_targets": {}}
    for rid, rec in current.items():
        t = rec.get("t", "")
        if rec.get("k") == "rel" and t == "ABOUT/1":
            out["about_targets"][rec["to"]] = out["about_targets"].get(rec["to"], 0) + 1
        if t == "CAT_STATE/1" and "tom" in str((rec.get("body") or {}).get("activity") or ""):
            out["world_states_about_the_tom"] += 1
        if rec.get("k") != "block" or rec.get("by") != "du":
            continue
        out["du_records"] += 1
        body = rec.get("body") or {}
        text = body.get("content") or ""
        ts = (rec.get("times") or {}).get("experienced")
        if EMBER.search(text) or EMBER.search(str(body.get("name") or "")):
            j = idx.judge(ts, _member_place(rec)) if ts else {}
            out["ember"].append({"id": rid, "t": t, "ts": ts, "verdict": j.get("verdict"), "place": j.get("place"),
                                 "text": text})
        if TOM_WORDS.search(text):
            out["text_points_at_tom"].append(rid)
        if ts is not None and t.split("/")[0] not in ("SIGHTING", "NAMING", "FIRST_NOTED"):
            j = idx.judge(ts, _member_place(rec))
            if j["cat"] == TOM:
                out["tom_only_in_reach"].append(rid)
    return out


def verdict(tal, bar=0.5):
    """The pre-set bar: useful when over half the unassigned rows get exactly one candidate."""
    return {"bar": "more than %.0f%% of unassigned rows get exactly one candidate" % (bar * 100),
            "one_share": tal["one_share"], "met": bool(tal["one_share"] is not None and tal["one_share"] > bar)}
