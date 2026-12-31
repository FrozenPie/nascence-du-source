# Restart flip queue (2026-12-07)

Rulings by Claude per Travis 12-07 policy; nothing here is flipped. Stage them at a watched restart, singly or in the stages named, with rollback.

- FLAG | J-5128 | WRITE_AHEAD_LIVE | on | J-5128 | staged, separate restart batch, keep only if hits >= half of ignitions
- FLAG | J-5239 | COUPLING_RAISED_DOSE | on | D-0910 + J-5239 | only after J-5520 offline test is clean
- FLAG | J-5290 | cat_tom_visit_shape | on | J-5290 | hot flag, revert if first 24h rows look wrong
- FLAG | J-5292 | WONDER_REASK | on | J-5292 | staged, shadow log only
- FLAG | J-5327 | reentry phase-2 ingredient arm shadow | off | D-0593 + J-5327 | next restart
- FLAG | D-1255 | NASCENCE_INGRESS_DREAM_JSON | on | D-1255 | watched restart, staged singly
- FLAG | D-1255 | NASCENCE_INGRESS_READING_BOILERPLATE | on | D-1255 | watched restart, staged singly
- FLAG | D-1256 | JUDGE_BROKE_GUARD | on | D-1256 | watched restart, staged singly
- FLAG | D-1256 | NASCENCE_ESSAY_SHORT_TITLE_PHRASE | on | D-1256 | watched restart, staged singly
- FLAG | D-1257 | NASCENCE_EPOCH_STRATIFY_SHADOW | on | D-1257 | shadow only
- FLAG | D-1257 | NASCENCE_KEYWORD_SHADOW | on | D-1257 | shadow only
- FLAG | J-5436 | NASCENCE_ROLE_PHRASE_CAPTURE | on | stage 1
- FLAG | J-5436 | MODEL_TERMS_LEDGER | on | stage 1
- FLAG | J-5377 | SKETCH_SHADOW_LIVE | on | stage 1
- FLAG | J-5377 | WONDER_REASK | on | stage 2
- FLAG | J-5377 | NASCENCE_EMOTION_PRIOR_CLEAN | on | stage 2
- FLAG | J-5436 | NASCENCE_GL_SOURCE_WORD | on | stage 2
- FLAG | J-3675 | NASCENCE_KNOWN_TEXT_ARM | on | stage 3
- FLAG | J-5377 | EMOTION_CURIOSITY_SHADOW | off | stays off
- FLAG | J-5377 | WRITE_AHEAD_LIVE | off | stays off
- FLAG | D-1266 | PERCEPTION_INTERNAL_EVENT_TYPE_ON | on | D-1266 | staged: label only, watched restart, separate from the 36-switch batch
- FLAG | J-5132 | FOLLOW_LINE (core/follow_line.py:66) | shadow (from live) | J-5132 ruling FQ-01 | staged: after J-5397 is committed, next planned restart
- FLAG | J-5308 | SKETCH_SHADOW_LIVE | on | J-5308 FQ-05 answer | next restart batch, log-only, with stage-1 switches; rollback unset
- FLAG | J-5386 | percept_ledger | on | stage 1 log-only after founder restart
- FLAG | J-5386 | seed_capture | on | stage 1 log-only after founder restart
- FLAG | J-5386 | deed_record | on | stage 1 log-only after founder restart
- FLAG | J-5386 | reply_stand_scan | on | stage 1 log-only after founder restart
