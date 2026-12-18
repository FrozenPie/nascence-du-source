# DuX1 native writer #1: cat sightings as claims with plural assessments (2026-11-30)

Purpose (founder, 2026-11-30): DuX1 is a tool for writing and linking things no old store could hold: knowledge, confidence, relationships.
Lab only, nothing in Du reads it. Code `scripts/dux1/native_sightings.py`, tests `tests/test_native_sightings.py` (suite 117/117),
output `docs/lab/dux1_native_cat_data/` (journal, projection). Methods and the two rules below are Claude's, not the founder's.

## What was written, natively
391 look rows (cat_referent_ledger.jsonl) become: 2 ENTITY (tom, grey), 391 SIGHTING (the ledger row whole, never changed), 391 CLAIM
("the cat in this sighting was tom", claim_status proposed), 782 ASSESS (two methods per claim), and ABOUT / ASSESSES / SUPPORTS relations,
all `by script`, status candidate. Validator 0 errors; the per-claim outcomes read back equal.

## What the old ledger could not say, and this can
| Standing of a claim (nothing averaged) | Claims |
|---|---|
| Both methods support (label tom AND inside a logged visit) | 2 |
| One method supports, the other silent | 22 (14 label only, 8 window only) |
| Against only (label grey) | 3 |
| Neither method has evidence | 364 |

Same counts as J-5223 (F-6100), but now each is a queryable record with its method, version, reason and evidence ids. The existing
query door answered `evidence_for(claim)` unchanged: both assessments, the entity and the sighting, each link marked candidate.

## Two design points that came out of building it
1. A look outside every visit window is `no_evidence`, never `against`: the windows come from the same writer as the visits, so silence is
   not absence. A single label field cannot carry that difference.
2. The window method cannot ever contradict the text-cue method here; a real contradiction needs a method that can say `against`
   (for example the grey cat's gauge location, `cat_presence_gauge her_location`, n=3 so far). That is the natural writer-2 extension.

## Not done
No new field was added to Du or to any live writer; the live shadow writer (J-5226) would later feed this with world context per
sighting. Claim and assess type names are not yet in a schema volume (default catalogue only).
