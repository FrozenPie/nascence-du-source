# J-5037 Lane 2 empty-object rate: hub-side vs prompt (offline replay, Du down)

Replayed 80 real Lane 2 payloads (percept_lines from data/lane2_shadow.jsonl, shore and garden, no clock line, since the 10-29 boot; 60 uniform from ticks and skips, 20 from final-empty skips) against the live Witness seat :11444, sequentially, request body identical to core.lane2._ask. Two runs 43 minutes apart (A1 16:13, A2 16:57 on 2026-11-30), different shuffle orders. No hint or avoid line was added (the logged percept_lines carry only the percept part). Live DB (data/memory/nascence.db) size/mtime unchanged across both runs; run in lab_env isolate(db="empty").

| run | first-call empty | 95% CI (Wilson) | population stratum | hard stratum | median gen_s (ok replies) |
|---|---|---|---|---|---|
| A1 | 15/78 = 0.19 | 0.12-0.29 | 11/58 | 4/20 | 32.8 |
| A2 | 19/78 = 0.24 | 0.16-0.35 | 12/58 | 7/20 | 18.4 |

Per payload (76 payloads that returned a real reply in both runs): both empty 14, neither 56, mixed 6. P(A2 empty | A1 empty) = 0.93, P(A2 empty | A1 ok) = 0.08, phi 0.78, Fisher one-sided p 2e-10. Under independence at these rates about 3.6 payloads would be empty twice, not 14.

Hub speed changed 1.8x between the runs (other Ramses load) while the empty rate did not move significantly. Empty replies are 8 eval tokens at about 3-5 s.

daily_rate.py / daily_rate.json: the daily first-call empty rate (41 days from 10-04) against load proxies. Spearman: other Ramses calls 0.54, jobs done 0.51, data/_lab dirs 0.29. These are confounded with era and Du's own volume and are not causal evidence.

Files: sample.json (the 80 payloads), replay.py, run_A1.jsonl, run_A2.jsonl, summarize.py, always_empty_ids.json.
