import json,sys
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
R=[json.loads(l) for l in open(Path(__file__).parent/"sample.jsonl",encoding="utf-8")]
for r in R[int(sys.argv[1]):int(sys.argv[2])]:
    print(f"#{r['id']} @{r['location']} | ctx: {' // '.join(r['context'])}\n  >> {r['text']}")
