# Lab data inventory, 2026-12-02

What the DuX1 lab folders under `docs/lab/` hold after today's work, and what to do with each in git. Nothing in git
or `.gitignore` was changed. Sizes are on disk at 11:30 NZDT. Run times are guesses; no script was rerun.

`.gitignore` today excludes `data/`, `docs/lab/jsondu_phase0/` and `docs/lab/dux1_phase0/` volumes and exports, and
`docs/lab/J-5177_data/*.dux1` and `*.f32`. None of the folders below is excluded.

| Folder | Size, files | Git now | Du's private text |
|---|---|---|---|
| `dux1_streams_data` | 7.4 MB, 5 | tracked, modified | none |
| `dux1_alias_data` | 8.2 MB, 13 | untracked | none |
| `dux1_cat_data` | 9.5 MB, 7 | untracked | yes, about 2.7 MB |
| `dux1_cat_tuple_data` | 26.8 MB, 9 | untracked | yes, about 5 MB |
| `dux1_neardup_data` | 19.7 MB, 17 | untracked | yes, about 5 MB plus vectors |
| `geometry_retests_2026-12-02` | 12 KB, 2 | untracked | none |

Also present, unchanged today, already tracked: `dux1_crossvol_data` (0.2 MB, cat ledger copies of 12-01) and
`dux1_native_cat_data` (2.8 MB, 11-30). Both hold rows copied from Du's cat ledgers. Not reviewed further.

## Each folder

**`dux1_streams_data`.** The factory map: 61 data streams, their hops and factories, as three volumes
(`factory_map.dux1` 1.9 MB, `factory_review.dux1` 0.9 MB, `schema.dux1`), a manifest and `projection.sqlite`
(4.6 MB). Written by `scripts/dux1/native_streams.py` from tables in that script and the code map. It describes
code, not Du. Rerun rebuilds it (a minute or so, guess). The sqlite file is a derived index and changes on every
rebuild, so each commit carries 4.6 MB of binary churn.
*Recommend:* keep the three volumes and manifest in git; move `projection.sqlite` out of git and rebuild it.

**`dux1_alias_data`.** A copy of the streams volumes with three runs of claims appended (alias claims, STANDS_FOR
claims, the 25 named-station records), plus lists: `spellings.tsv`, `claims.tsv`, `stands_claims.tsv`,
`named_stations.tsv`, `changes_unresolved.tsv` and three measure files. Written by `alias_dump.py`,
`alias_claims.py`, `stands_claims.py` and `named_stations.py`, in that order, from `dux1_streams_data`. The agent's
readings are tables inside those scripts, so a rerun gives the same claims (a few minutes, guess). No private text.
*Recommend:* keep the `.tsv` and `.json` lists in git (0.14 MB, they are the evidence for F-6332 and D-1227,
D-1233 to D-1235); keep `volumes/` out of git and regenerate.

**`dux1_cat_data`.** The cat as two linked volumes: `cat_world.dux1` (1.5 MB, 3,025 records, the world's account),
`du_cat.dux1` (1.2 MB, 2,742 records: Du's sightings, deeds, thoughts and namings), `cat_observer.dux1`, schema,
manifest, `projection.sqlite` (5.0 MB) and `src/cat_extract.json` (1.5 MB, the rows pulled from live stores).
Written by `scripts/dux1/cat_sources.py` (reads `data/`, read only) then `cat_volumes.py`. Rerun rebuilds it, but
from live stores that have moved on, so counts will differ; `src/cat_extract.json` is the pin that makes today's
numbers repeatable. Du's own thoughts about the cat are here whole. It also holds the Ember row the founder says is
test contamination.
*Recommend:* keep out of git and regenerate; keep in git only `manifest.json` and the report. If the pin matters,
keep `src/cat_extract.json` outside the repo.

**`dux1_cat_tuple_data`.** Another agent is still writing here; read only, not opened. `cat_tuple_observer.dux1`
(7.3 MB), `du_cat_refs.dux1` (5.1 MB, Du's references to the cat), `projection.sqlite` (14.5 MB), small `.tsv` and
`summary.json`. Written by `scripts/dux1/cat_tuple_run.py` with `cat_tuple_sources.py`, from the cat ledgers,
`data/geometry_tuples.jsonl` (291 MB, streamed) and the `dux1_cat_data` volumes. Rerun rebuilds it (several
minutes, guess; needs `dux1_cat_data` first).
*Recommend:* keep out of git and regenerate; keep `summary.json`, `brackets.tsv`, `checked_rows.tsv` and
`manifest.json` (about 30 KB) as the manifest and sample, after a check that the two `.tsv` files quote no thought
text.

**`dux1_neardup_data`.** The near-duplicate test (F-6336). `sample.jsonl` and `dense.jsonl` (1.8 MB each: 5,000
inner thoughts and a dense stretch, text whole), `sample_embeddings.npy` (7.7 MB), `pairs_ge_0.60.tsv` (4.4 MB),
`to_label.tsv`, `labelled_pairs.tsv` (0.1 MB, the agent's labels), `verdict.json`, analysis files, and `volume/`
(442 candidate claims and 607 thoughts copied whole). Written by `scripts/dux1/neardup_cosine.py` (reads
`data/memory/nascence.db`, read only) then `neardup_steps.py`. The sample and pairs rebuild in minutes (guess).
**The labels do not**: they are one agent's reading and a rerun of the script cannot make them. This folder holds
the most private text of the five.
*Recommend:* keep out of git. Keep in git only `verdict.json`, `analysis.json`, `dense_analysis.json` and
`volume_info.json`. Keep `labelled_pairs.tsv` somewhere safe outside git (it quotes thought pairs); it is the one
file here that cannot be regenerated.

**`geometry_retests_2026-12-02`.** Two small markdown files (`PREREGISTRATION.md`, `R2_RUBRIC.md`), another
agent's work in progress. No data yet.
*Recommend:* keep in git; a pre-registration is only worth something if it is committed before the run.

## The one general point

Every folder carries a `projection.sqlite` (31 MB across the five). It is a derived index, rebuilt from the
volumes, binary, and different on each build. A single ignore line for `docs/lab/**/projection.sqlite` would remove
most of the weight. That, and whether Du's private text may sit in git at all (two tracked folders already hold
cat ledger rows), are founder calls. Not opened as decisions here.
