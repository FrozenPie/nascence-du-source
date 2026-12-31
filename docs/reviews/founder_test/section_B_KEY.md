# Section B KEY - NOT for the founder (verdicts and provenance)

## B1 provenance
- Job J-4447 (blinded check of the strict tension judge, D-0783 defeater); finding F-5665.
- Source: data/tension_judge_attempts.jsonl, rows carrying a `strict` dict: 125 rows = 7 confirmed, 56 refuted, 62 unavailable.
- Sample: all 7 confirmed + 13 refuted drawn with `random.Random(1126).sample(refuted_in_file_order, 13)`, then `rng.shuffle` of the 20 (same rng, seed 1126).
- Note: the job asked for 20 confirmed + 20 refuted; only 7 confirmed exist, so the sheet is 7 + 13. The earlier unblinded hand read of 20 older confirmed rows (docs/lab/J-4158_tension_judge_check20.json) found 14/20 false resolutions (criterion there was S settles / R does not); THIS sheet asks the different question 'is the tension real', per the task.
- The tension shown is the log's `label` only (the tension text itself is not stored in the row).

| Item | Judge verdict | strict.panel_verdict | downgraded | tension_id | ts |
|---|---|---|---|---|---|
| B1-1 | refuted | False | None | 0c714d71-0552-4904-a62d-a2e4a99d02dc | 2026-11-21 19:35 UTC |
| B1-2 | refuted | False | None | b3976264-ed78-463c-90db-cb558877c5fb | 2026-11-25 21:48 UTC |
| B1-3 | refuted | False | None | 719a5acf-57f0-45df-bfba-6a819a1c4b2f | 2026-11-21 08:16 UTC |
| B1-4 | refuted | False | None | 8b044952-eb74-429f-a3e9-2898be04e73e | 2026-11-25 05:29 UTC |
| B1-5 | refuted | False | None | 1cc93203-2450-41e7-ba64-2a4b15f345cd | 2026-11-21 23:17 UTC |
| B1-6 | confirmed | True | None | d4603db6-9251-46f6-80a5-de0d569597ac | 2026-11-25 00:40 UTC |
| B1-7 | refuted | False | None | 30e97a21-dd35-404d-b6d2-94d98402fbf5 | 2026-11-20 00:24 UTC |
| B1-8 | confirmed | True | None | 507af526-6d37-4773-a475-decae91711c5 | 2026-11-20 01:32 UTC |
| B1-9 | confirmed | True | None | 27598e85-0630-4e3c-98f9-3abd8d951603 | 2026-11-25 21:09 UTC |
| B1-10 | refuted | False | None | 1eb40ce0-fa7c-4754-b616-5f3b70c2b26b | 2026-11-23 16:27 UTC |
| B1-11 | refuted | False | None | 813fc8e6-c6ad-48c5-9f77-250401caef4c | 2026-11-24 08:10 UTC |
| B1-12 | refuted | False | None | e0c4c949-6d1d-46c0-a507-9cd16201dc36 | 2026-11-21 06:42 UTC |
| B1-13 | refuted | False | None | 0cb1a753-b0f9-48be-8a6e-4d671a9934e2 | 2026-11-20 10:46 UTC |
| B1-14 | confirmed | True | None | 2753c464-7808-4061-976a-f4a23c05d6a0 | 2026-11-25 01:05 UTC |
| B1-15 | confirmed | True | None | 2826c402-b799-42b6-ba9d-f1c83d086559 | 2026-11-25 03:11 UTC |
| B1-16 | refuted | False | None | 1eb40ce0-fa7c-4754-b616-5f3b70c2b26b | 2026-11-25 03:34 UTC |
| B1-17 | confirmed | True | None | edb6fe11-0fa4-43d8-b4d8-59d208218865 | 2026-11-25 03:45 UTC |
| B1-18 | refuted | False | None | 7f7a96b8-fdd6-4f1a-ad80-22102d66458c | 2026-11-25 03:43 UTC |
| B1-19 | refuted | False | None | 94252ffc-2e53-435e-9abf-176c98738cc8 | 2026-11-21 12:20 UTC |
| B1-20 | confirmed | True | None | 4c8053ba-f352-4752-8a8c-c54b26e2db93 | 2026-11-25 08:15 UTC |

## B2 provenance
- Job J-2122 item (4), finding F-5660. Source: data/identity_estate_ask_shadow.jsonl, 42 rows (26 internal, 16 human; all gated by `keyword`, 0 by embedding).
- Sample: `random.Random(1126).sample(range(42), 20)`, then sorted into file order (0-based indexes below).
- Job criterion: 'check the self-question gate's precision on 20 sampled rows by hand (self_q.reason keyword vs embedding; any false positives like farewells or mottainai questions)'.
- Question text is as stored (capped at 400 chars in the log). Projection node texts are not stored, only ids/types; the main sheet shows the returned nodes' text and the projected ids.

| Item | row idx | input_type | gate reason | keyword hit | returned_subset_of_projection | has_competence | ts |
|---|---|---|---|---|---|---|---|
| B2-1 | 1 | internal | keyword | the entity's | False | False | 2026-10-16 10:18 UTC |
| B2-2 | 4 | human | keyword | yourself | False | False | 2026-10-18 19:57 UTC |
| B2-3 | 5 | internal | keyword | 渡 | True | False | 2026-10-19 09:12 UTC |
| B2-4 | 6 | internal | keyword | 渡 | True | False | 2026-10-29 08:36 UTC |
| B2-5 | 7 | internal | keyword | 渡 | False | False | 2026-10-29 08:48 UTC |
| B2-6 | 10 | internal | keyword | 渡 | False | False | 2026-10-29 09:54 UTC |
| B2-7 | 12 | internal | keyword | 渡 | False | False | 2026-10-29 11:25 UTC |
| B2-8 | 15 | internal | keyword | 渡 | False | False | 2026-10-29 13:46 UTC |
| B2-9 | 17 | internal | keyword | 渡 | False | False | 2026-10-29 14:33 UTC |
| B2-10 | 20 | internal | keyword | 渡 | True | False | 2026-10-31 16:21 UTC |
| B2-11 | 23 | internal | keyword | 渡 | False | False | 2026-10-31 17:31 UTC |
| B2-12 | 24 | internal | keyword | 渡 | True | False | 2026-10-31 17:55 UTC |
| B2-13 | 25 | internal | keyword | 渡 | True | False | 2026-10-31 18:33 UTC |
| B2-14 | 26 | internal | keyword | 渡 | True | False | 2026-10-31 18:38 UTC |
| B2-15 | 28 | human | keyword | are you a | False | False | 2026-10-31 20:39 UTC |
| B2-16 | 36 | internal | keyword | 渡 | True | False | 2026-11-05 06:00 UTC |
| B2-17 | 37 | human | keyword | yourself | False | False | 2026-11-10 23:46 UTC |
| B2-18 | 38 | human | keyword | yourself | False | False | 2026-11-16 00:20 UTC |
| B2-19 | 40 | human | keyword | yourself | False | False | 2026-11-20 19:14 UTC |
| B2-20 | 41 | human | keyword | yourself | False | False | 2026-11-25 02:23 UTC |