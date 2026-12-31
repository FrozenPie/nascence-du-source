"""J-5194 generator (lab, synthetic, no live data, no core import). Re-runnable, fixed seed.

Builds a synthetic world where every relationship is known by construction, converts it with the REAL DuX1
converter path (convert.world_records / memory_records / sameness_records -> journal.run_conversion ->
projection.build -> validate), writes docs/lab/J-5194_data/volumes, and writes + freezes the ground truth
(truth_frozen.json + .sha256) BEFORE any retrieval method exists in this run.

  python scripts/dux1/j5194_generate.py
"""
import hashlib, json, os, random, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import convert as C, journal as J, projection as P, validate as V   # noqa: E402

SEED = 5194
OUT = os.path.join(C.REPO, "docs", "lab", "J-5194_data")
VOL = os.path.join(OUT, "volumes")
T0 = 1.80e9
DAY = 86400.0

# ---- vocabulary: each concept has 4 surface forms so observations of one thing are worded differently
def syn(s): return [x.split("/") for x in s.split()]
NOUNS = syn("lantern/lamp/beacon/glowfly teapot/kettle/urn/samovar chair/stool/seat/bench key/latchkey/opener/skeleton "
            "mirror/looking-glass/reflector/glass clock/timepiece/chronometer/ticker bell/chime/gong/clapper "
            "basket/hamper/wicker/creel book/volume/tome/ledger ladder/steps/stairs/climber compass/needle/bearing/pointer "
            "drum/tabor/tympan/barrel violin/fiddle/strings/rebec map/chart/plan/atlas coat/cloak/mantle/jacket "
            "boat/skiff/dinghy/punt stone/boulder/cobble/rock lock/padlock/bolt/fastener rope/cord/line/tether "
            "cup/mug/goblet/chalice door/hatch/gate/portal pipe/flute/whistle/reed spade/shovel/digger/trowel "
            "candle/taper/wick/tallow mask/visor/veil/face feather/plume/quill/pinion bottle/flask/phial/vial "
            "hammer/mallet/maul/sledge needle/bodkin/awl/pin frame/casing/mount/border wheel/disc/roller/hoop "
            "knife/blade/dagger/cutter coin/token/medal/piece seed/kernel/grain/pip vase/jar/crock/pot")
COLORS = syn("red/crimson/scarlet/ruddy blue/azure/cobalt/navy green/emerald/verdant/mossy yellow/amber/golden/saffron "
             "white/ivory/pallid/milky black/ebony/sooty/inky grey/ashen/leaden/silvery brown/umber/tawny/chestnut "
             "purple/violet/plum/mauve orange/tangerine/rusty/copper pink/rosy/blush/coral")
MATERIALS = syn("wooden/timber/oaken/carved iron/ferrous/forged/rusted glass/crystal/vitreous/pane clay/ceramic/earthen/terracotta "
                "woven/wicker/braided/plaited bronze/brassy/metallic/cast paper/papery/parchment/vellum cloth/fabric/linen/woollen "
                "stone/granite/flinty/marble")
PLACES = syn("kitchen/scullery/galley/pantry garden/orchard/allotment/lawn attic/loft/garret/rafters cellar/basement/vault/undercroft "
             "harbour/quay/wharf/dock meadow/field/pasture/paddock workshop/forge/smithy/shed library/study/reading-room/archive "
             "hallway/corridor/passage/landing chapel/shrine/vestry/nave market/bazaar/square/stalls")
ACTS = ["noticed", "found", "handled", "examined", "remembered", "glimpsed", "weighed", "measured", "described", "sketched"]
FILL = ["slowly", "carefully", "again", "twice", "at dusk", "at dawn", "in rain", "in silence", "alone", "with Mara", "with Teodor"]
TOPICS = syn("harvest/gathering/reaping/crop ferry/crossing/passage/boatman tax/levy/tithe/duty wedding/marriage/union/nuptials "
             "flood/deluge/overflow/spate fever/illness/sickness/ague mill/grinder/quern/millstone bridge/viaduct/span/crossway")
PEOPLE = ["Alder", "Briar", "Corvin", "Delphine"]
# unrelated-by-text vocabularies for the 'cannot be inferred' pairs and background frags
UN_A = ["The thunder rolled behind the quarry and nobody spoke at supper.", "Counting stairs in the lighthouse until the lamp turned.",
        "A moth beat against the window of the pharmacy all night.", "He folded the telegram into a boat and set it afloat.",
        "The choir practised one hymn eleven times in the cold.", "Frost wrote its alphabet over the greenhouse panes.",
        "She hummed a tune whose name nobody could recall.", "Salt crusted the rail of the old pier by morning.",
        "A kite caught on the chimney and stayed there all winter.", "The ferryman kept a tally in chalk on the wall.",
        "Someone left a shoe on the milestone outside the village.", "Bread cooled on the sill while the clock stopped."]
UN_B = ["Quiet arithmetic of rent, candles and borrowed umbrellas.", "Ink blotted the third column of the harbour ledger.",
        "Seven hens refused the coop and roosted on the well.", "A stranger asked directions to a town that had burned.",
        "The orchestra tuned to a note nobody was playing.", "Sparrows argued over crumbs beneath the courthouse steps.",
        "Lavender dried in bundles above the cold stove.", "The postman whistled one phrase and then forgot it.",
        "Rain filled the footprints leading up to the gate.", "A sleeping dog blocked the narrow door of the bakery.",
        "Wool snagged on the thorn gave away the shortcut.", "The accordion wheezed in the empty tavern till closing."]
SCENE_T = ["I stand in a {a} {pl} and the air feels {m}.", "A {n} lies on the floor and nobody comes for it.",
           "I climb toward a {a} light and the stairs keep changing.", "Voices talk behind a {m} door I cannot open.",
           "The water rises in the {pl} but it is warm and slow.", "I wake inside the dream and the {n} is still there."]
SCENE_A = ["pale", "grey", "narrow", "wide", "silent", "humming", "crooked", "bright", "dim", "tall", "low", "damp"]
SCENE_PL = ["room", "hall", "yard", "tunnel", "shop", "field", "tower", "cellar", "street", "boathouse"]
SCENE_M = ["heavy", "sweet", "thin", "cold", "close", "strange", "still", "tight"]
DREAM_WORDS = ["thistle", "lantern-moth", "copperwood", "saltglass", "velvet-bell", "ashfern", "quillwing", "marrowlight",
               "tidewick", "emberroot", "hollowstar", "mistwheel"]
SRC_T = ["Today I spent hours near the {w} and thought about little else.", "I mended things all afternoon and ate late.",
         "We walked to the {w} and talked about the coming weather.", "A quiet day of sorting letters and sweeping.",
         "I kept thinking about the {w} while carrying water.", "Nothing much happened; the light was long and yellow.",
         "The {w} came up in conversation twice before supper.", "I slept badly and read the same page four times.",
         "Somebody gave me a {w} and I did not know what to say.", "A day of rain, soup and counting jars.",
         "I drew the {w} from memory and got it wrong.", "We argued mildly about whose turn it was to cook."]


def pick(rng, concept):
    return rng.choice(concept)


def build():
    rng = random.Random(SEED)
    world, frags, edges = {}, [], []
    truth = []       # questions
    ctr = {"frag": 0, "edge": 0, "obs": 0, "inf": 0}

    def add_frag(text, ts, group=None):
        ctr["frag"] += 1
        fid = "F%04d" % ctr["frag"]
        frags.append({"fragment_id": fid, "timestamp": ts, "content": text, "temp": "warm"})
        return "frag:" + fid

    def add_edge(a, b, typ, sk="fragment", dk="fragment", ts=None):
        ctr["edge"] += 1
        edges.append({"edge_id": ctr["edge"], "src_kind": sk, "src_id": a.split(":", 1)[1], "dst_kind": dk,
                      "dst_id": b.split(":", 1)[1], "edge_type": typ, "created": ts})

    # ---------------- objects, observations, hypotheses
    combos = []
    for _ in range(80):
        combos.append((rng.randrange(len(NOUNS)), rng.randrange(len(COLORS)), rng.randrange(len(MATERIALS)), rng.randrange(len(PLACES))))
    decoys = rng.sample(range(80), 20)                 # 20 objects get an identical twin: different object, same wording
    combos = combos + [combos[i] for i in decoys]
    rng.shuffle(combos)
    obj_obs, obj_hyp, hyp_meta = {}, {}, {}
    burst_pool = [T0 + rng.uniform(0, 60) * DAY for _ in range(70)]
    for k, cb in enumerate(combos):
        oid = "obj%03d" % k
        base = rng.choice(burst_pool) if k % 5 == 0 else T0 + rng.uniform(0, 60) * DAY   # 20 objects share an hour with others
        spread = 1500 if rng.random() < 0.7 else 2 * DAY
        n = rng.randint(3, 8)
        obs = []
        for j in range(n):
            ctr["obs"] += 1
            oi = "O%04d" % ctr["obs"]
            feats = {}
            attrs = [("noun", NOUNS, cb[0]), ("color", COLORS, cb[1]), ("material", MATERIALS, cb[2]), ("place", PLACES, cb[3])]
            for nm, voc, idx in rng.sample(attrs, rng.choice([2, 3])):
                feats[nm] = pick(rng, voc[idx])
            ts = base + rng.uniform(0, spread)
            obs.append({"observation_id": oi, "timestamp": ts, "action": rng.choice(ACTS) + " " + rng.choice(FILL),
                        "features": feats, "provenance": "measured"})
        obj_obs[oid] = [o["observation_id"] for o in obs]
        world[oid] = {"kind": "thing", "observations": obs, "inferences": []}
    # hypotheses with supersedes chains on 30 objects
    chosen = rng.sample(sorted(world), 30)
    for oi_, oid in enumerate(chosen):
        cb = combos[int(oid[3:])]
        L = rng.choice([1, 2, 2, 3, 4])
        chain = []
        obs = world[oid]["observations"]
        for h in range(L):
            ctr["inf"] += 1
            iid = "H%04d" % ctr["inf"]
            sup = sorted(rng.sample([o["observation_id"] for o in obs], rng.randint(2, min(4, len(obs)))))
            tmax = max(o["timestamp"] for o in obs if o["observation_id"] in sup)
            ts = tmax + (rng.uniform(60, 1500) if (h == 0 or oi_ % 2 == 0) else rng.uniform(2, 12) * DAY)
            mat = pick(rng, MATERIALS[rng.randrange(len(MATERIALS))] if h else MATERIALS[cb[2]])
            nn = pick(rng, NOUNS[cb[0]])
            if h == 0 or oi_ % 3 != 0:
                txt = "I think this %s is %s and probably belongs near the %s." % (nn, mat, pick(rng, PLACES[cb[3]]))
            else:       # a revision whose wording shares nothing with the claim it replaces
                txt = rng.choice(["On reflection my earlier reading was mistaken.", "I now see the matter quite differently.",
                                  "Having looked again, the first idea does not hold."])
            hyp = {"inference_id": iid, "timestamp": ts, "hypothesis": txt, "supporting_observations": sup,
                   "outcome": "pending", "superseded_by": None}
            if chain:
                chain[-1]["superseded_by"] = iid
            chain.append(hyp)
        world[oid]["inferences"] = chain
        for h in range(len(chain)):
            hyp_meta[chain[h]["inference_id"]] = {"obj": oid, "pos": h, "prev": chain[h - 1]["inference_id"] if h else None,
                                                  "sup": chain[h]["supporting_observations"]}
    # OB questions: one observation per object -> its siblings; HS: hypothesis -> supporting obs; HV: hypothesis -> predecessor
    for oid, ids in sorted(obj_obs.items()):
        q = rng.choice(ids)
        truth.append({"family": "OB", "query": "obs:" + q, "truth": ["obs:" + x for x in ids if x != q], "cand": "obs"})
    for hid, m in sorted(hyp_meta.items()):
        truth.append({"family": "HS", "query": "hyp:" + hid, "truth": ["obs:" + x for x in m["sup"]], "cand": "obs"})
        if m["prev"]:
            truth.append({"family": "HV", "query": "hyp:" + hid, "truth": ["hyp:" + m["prev"]], "cand": "hyp"})

    # ---------------- dreams: near-identical scenes across dreams
    nd = 12
    src_of = {}
    dream_scene_ids = {}
    for d in range(nd):
        dw = DREAM_WORDS[d]
        night = T0 + (d // 3) * 5 * DAY + rng.uniform(0, 2) * DAY if d < 9 else T0 + 20 * DAY    # last 3 dreams are the same night
        order = list(range(6))
        sc_ids = []
        for slot in range(6):
            txt = SCENE_T[slot].format(a=rng.choice(SCENE_A[:4]), pl=rng.choice(SCENE_PL[:3]), m=rng.choice(SCENE_M[:3]),
                                        n=rng.choice(["key", "bell", "cup"]))
            if slot in (0, 2, 4):     # the dream's own word appears in 3 of 6 scenes
                txt += " The %s is there too." % dw
            ts = night + (slot * 90 + rng.uniform(0, 60)) if d < 9 else night + slot * 70 + d * 20 + rng.uniform(0, 30)
            sc_ids.append(add_frag(txt, ts, "dream%02d" % d))
        dream_scene_ids[d] = sc_ids
        # the waking source: half mention the dream word (inferable), half do not
        stxt = SRC_T[d] if d % 2 == 0 else SRC_T[d].replace("{w}", "afternoon")
        stxt = stxt.format(w=dw) if "{w}" in stxt else stxt
        sid = add_frag(stxt, night - 0.5 * DAY - rng.uniform(0, 3600), "src%02d" % d)
        src_of[d] = sid
        for s in sc_ids:
            add_edge(s, "dream:D%02d" % d, "part_of", dk="dream")
            add_edge(s, sid, "dreamt_from")
    for d, sc in dream_scene_ids.items():
        for s in sc:
            truth.append({"family": "DP", "query": s, "truth": [x for x in sc if x != s], "cand": "frag"})
            truth.append({"family": "DR", "query": s, "truth": [src_of[d]], "cand": "frag"})

    # ---------------- correspondence: similar content across threads, shared participants
    letters_by_thread = {}
    for t in range(10):
        a, b = rng.sample(PEOPLE, 2)
        topic = TOPICS[t % len(TOPICS)]
        start = T0 + rng.uniform(0, 50) * DAY
        n = rng.randint(4, 6)
        ids, prev = [], None
        for i in range(n):
            snd, rcv = (a, b) if i % 2 == 0 else (b, a)
            txt = "Dear %s, regarding the %s: %s" % (rcv, pick(rng, topic), rng.choice(
                ["please confirm the date soon.", "I will bring what we agreed.", "the weather may change our plans.",
                 "nothing has been settled yet.", "we should meet before the end of the week.", "send word when you can."]))
            fid = add_frag(txt, start + i * rng.uniform(0.5, 2) * DAY, "thread%02d" % t)
            add_edge(fid, "person:" + rcv, "wrote_to", dk="person")
            add_edge(fid, "person:" + snd, "received_from", dk="person")
            if prev:
                add_edge(fid, prev, "answers")
            ids.append(fid); prev = fid
        letters_by_thread[t] = ids
    for t, ids in letters_by_thread.items():
        for s in ids:
            truth.append({"family": "CO", "query": s, "truth": [x for x in ids if x != s], "cand": "frag"})

    # ---------------- exact duplicates (no edge between twins)
    for i in range(15):
        txt = "Duplicate note %d: " % i + rng.choice(UN_A + UN_B)
        t1 = T0 + rng.uniform(0, 60) * DAY
        t2 = t1 + (rng.uniform(60, 1800) if i < 8 else rng.uniform(5, 30) * DAY)
        a = add_frag(txt, t1, "dup%02d" % i); b = add_frag(txt, t2, "dup%02d" % i)
        truth.append({"family": "DUP", "query": a, "truth": [b], "cand": "frag"})
        truth.append({"family": "DUP", "query": b, "truth": [a], "cand": "frag"})

    # ---------------- relationship that cannot be inferred from text (edge only), near and far in time
    for i in range(20):
        ta, tb = UN_A[i % 12], UN_B[(i * 5 + 3) % 12]
        t1 = T0 + rng.uniform(0, 60) * DAY
        near = i < 10
        t2 = t1 + (rng.uniform(30, 600) if near else rng.uniform(10, 40) * DAY)
        a = add_frag(ta, t1, "un%02d" % i); b = add_frag(tb, t2, "un%02d" % i)
        add_edge(b, a, "kept_from")
        truth.append({"family": "UN_near" if near else "UN_far", "query": a, "truth": [b], "cand": "frag"})
        truth.append({"family": "UN_near" if near else "UN_far", "query": b, "truth": [a], "cand": "frag"})

    # ---------------- background and controls: no relationships at all
    ctl = []
    for i in range(130):
        txt = "%s %s %s." % (rng.choice(["The", "A", "One"]), " ".join(rng.sample(SCENE_A + SCENE_M + [x[0] for x in NOUNS], 3)),
                             rng.choice(["rested by the " + rng.choice(SCENE_PL), "waited in the " + rng.choice(SCENE_PL), "was moved at noon"]))
        fid = add_frag(txt, T0 + rng.uniform(0, 60) * DAY, "bg%03d" % i)
        if i < 30:
            ctl.append(fid)
    for fid in ctl:
        truth.append({"family": "CTL", "query": fid, "truth": [], "cand": "frag"})
    return world, frags, edges, truth, {"n_objects": len(world), "n_frags": len(frags), "n_edges": len(edges)}


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if os.path.exists(OUT):
        for f in os.listdir(OUT):
            p = os.path.join(OUT, f)
            if f in ("volumes",):
                shutil.rmtree(p)
    os.makedirs(VOL, exist_ok=True)
    world, frags, edges, truth, info = build()
    # 1. FREEZE the truth before anything is converted or run
    for i, q in enumerate(truth):
        q["qid"] = "S%04d" % (i + 1)
    raw = json.dumps({"seed": SEED, "info": info, "questions": truth}, indent=0, sort_keys=True)
    qf = os.path.join(OUT, "truth_frozen.json")
    with open(qf, "w", encoding="utf-8") as f:
        f.write(raw)
    h = hashlib.sha256(raw.encode()).hexdigest()
    with open(os.path.join(OUT, "truth_frozen.sha256"), "w") as f:
        f.write(h + "  truth_frozen.json\n")
    print("frozen", h, len(truth), "questions")
    # 2. the real converter path
    wrecs, wiss = C.world_records(world)
    mrecs, miss = C.memory_records(frags, edges)
    lrecs = C.sameness_records(wrecs)
    desired = {"world": wrecs, "memory": mrecs, "links": lrecs}
    counts = J.run_conversion(VOL, "run-j5194", desired, {"synthetic": {"seed": SEED}}, ["world", "memory", "links"],
                              owner_prefix="to_dux1/", stats={"converter_issues": wiss + miss})
    proj = P.build(VOL)
    rep = V.validate_dir(VOL)
    print("counts", counts, "| issues", len(wiss + miss), "| validate ok", rep.ok, rep.records, "| projection", proj)
    json.dump({"info": info, "counts": counts, "validate_ok": rep.ok, "records": rep.records, "issues": wiss + miss},
              open(os.path.join(OUT, "build_summary.json"), "w"), indent=1, default=str)
    return 0 if rep.ok else 1


if __name__ == "__main__":
    sys.exit(main())
