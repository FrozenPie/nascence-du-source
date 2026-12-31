# Pre-registration: R2 third reader (J-5402)

Written before reader C saw any R2 window. The R2 bars in `PREREGISTRATION.md` do not change.

- **Reader C:** `gemma-4-26b-a4b` (Google; a different family from readers A and B, both Claude), the local
  CPU llama-server on :11442 (Q4_K_M, context 8192). Temperature 0, reasoning off, JSON output. One retry at 0.4 if
  the reply does not parse. No other model is substituted.
- **Input:** the whole `R2_RUBRIC.md` as the system message; one window (`id`, ten whole thoughts) as the user
  message, from the same blind batch files A and B read.
- **Deviation from A and B, named now:** they read in batches of 50; C reads one window per call.
- **Controls first:** four made-up windows, two plainly circling and two plainly moving. All four must be right,
  or no real window is read.
- **Reported:** Cohen's kappa C against A and C against B (three classes over 300; two classes where both decided),
  with a bootstrap 95% interval; Fleiss' kappa over the three readers; label counts; how C falls on the windows
  where A and B disagree.
- **Reading rule:** the pre-set "void if kappa < 0.6" was written for A against B and that result (0.477) stands.
  C does not overturn it. C against A and C against B are read against the same 0.6 line: both at or over it means
  the rubric carries across families and B was the looser pair; both under it means the label itself is not reliable
  enough to score a detector against.
- The T and baseline scores are not rerun (job briefing).
