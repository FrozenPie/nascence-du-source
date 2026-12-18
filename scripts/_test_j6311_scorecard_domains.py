"""J-6311: calibration_r and pred_gap are read inside each domain; a constant outcome reads 'cannot say'. Temp data only."""
import json, sys, tempfile, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import humanity_scorecard as hs

tmp = Path(tempfile.mkdtemp())
hs.DATA = str(tmp)
NOW = time.time()
MONTH = hs.periods(NOW)[0]


def run(rows):
    (tmp / 'prediction_error_log.jsonl').write_text(''.join(json.dumps(
        {'ts': NOW, 'domain': d, 'predicted': p, 'measured': m, 'gap': p - m}) + '\n' for d, p, m in rows), encoding='utf-8')
    hs.VALS.clear()
    hs.collect()
    return hs.table([MONTH])


# 'maths' always measures 1.0; inside 'recall' he is surer where he does better (r = +1). Pooled r would be negative.
maths = [('maths', 0.3, 1.0)] * 40
recall = [('recall', 0.2 + 0.01 * i, 0.3 + 0.01 * i) for i in range(20)]
t = run(maths + recall)
assert t['calibration_r'][MONTH] == {'v': 1.0, 'n': 20}, t['calibration_r']
assert t['pred_gap'][MONTH] == {'v': 0.1, 'n': 20}, t['pred_gap']
assert 'cannot say (40)' in '\n'.join(hs.render_domains([MONTH]))

t = run(maths)
assert t['calibration_r'][MONTH] == {'v': None, 'n': 0, 'cannot_say': 40}, t['calibration_r']
assert hs.fmt(t['pred_gap'][MONTH], 'pred_gap') == 'cannot say'
hs.render(t, [MONTH])

t = run([])
assert hs.fmt(t['calibration_r'][MONTH], 'calibration_r') == '-'
print('ALL PASS')
