"""J-5203 step 2: freeze the held-out sample. Seeded random 10,000 of the 82,630 moments (line index), written with its sha256 BEFORE any join result is looked at."""
import hashlib, json, random
N, K, SEED = 82630, 10000, 5203
idx = sorted(random.Random(SEED).sample(range(N), K))
body = json.dumps({"seed": SEED, "n_moments": N, "k": K, "method": "random.Random(seed).sample(range(n), k), sorted; index = 0-based line number in moments.jsonl", "indices": idx})
open("docs/lab/J-5203_data/sample_frozen.json", "w").write(body)
h = hashlib.sha256(body.encode()).hexdigest()
open("docs/lab/J-5203_data/sample_frozen.sha256", "w").write(h + "  sample_frozen.json\n")
print(h, len(idx))
