# J-5279 self-voice centroid replay (2026-12-09)
Harness docs/lab/J-5279_voice_replay.py (stored MiniLM embeddings, no model). Data: docs/lab/J-5279_data/result.json.
300 held-out Aug spontaneous thoughts vs matched library passages (mean topic cosine 0.562), centroid from data before each held-out day.
Pass mark: AUC >= ~0.55 with day-cluster bootstrap CI excluding 0.5. PASSED in all 12 cells (windows 7/14/30/60 x k 1/3/5).
Window 30, k=1: voice_sim AUC 0.871 [0.840,0.900]; voice_margin 0.942 [0.923,0.960]; library_sim only 0.783 [0.750,0.812]. Own thought has the higher margin in 99.6% of pairs; 98% of own thoughts have margin > 0 vs 54% of library passages.
voice_sim alone holds (read first, per script), so topic is not the whole signal; margin adds over lib_only. k and window barely matter (voice_sim 0.86-0.88).
Confounds: drift cos(centroid, held-out mean) 0.989; leakage none by construction; spontaneous share in window 0.79; library passages are a different distribution, so AUC is an upper bound on "own vs anything".
Next: shadow-fields build job (restart-gated), then the 14 Du-up-day read.
