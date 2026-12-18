"""Assemble docs/reviews/benchmark_report_2026-11-23.md from the generated data, the 11-18 baseline report, tonight's comparison tables and hand-written header/footer."""
from pathlib import Path
R = Path(r"C:\Nascence"); RV = R / "docs" / "reviews"; B = R / "docs" / "lab" / "moe_bench"
rd = lambda p: Path(p).read_text(encoding="utf-8", errors="replace")
head = rd(RV / "_report_header.md"); foot = rd(RV / "_report_footer.md"); gen = rd(RV / "_benchmark_report_generated.md")
i = head.index("## B. Last week"); exec_part, b_part = head[:i], head[i:]
j = gen.index("## E. Speed"); a_part, efi_part = gen[:j], gen[j:]
old = rd(R / "docs" / "lab" / "du_prompt_model_benchmark_results_2026-11-18.md").splitlines()
k = next(n for n, l in enumerate(old) if l.startswith("| Model | Backend / `num_ctx`")); mat = [l for l in old[k:k + 13] if l.startswith("|")]
p = next(n for n, l in enumerate(old) if l.startswith("| Model | Phase 3 Overall")); ph3 = [l for l in old[p:p + 10] if l.startswith("|")]
comp = rd(B / "COMPARISON.md").split("\n", 2)[2]; voice = rd(B / "voice" / "VOICE_COMPARISON.md").split("\n", 2)[2]
parts = [exec_part, a_part, b_part, "\n".join(mat), "", "Phase 3 blind open-ended evaluation and Stage B 10-fixture banks, same report (its grader, its scale):", "", "\n".join(ph3), "",
         "## C. This week's hot-lane model comparison (overnight 11-22/23; `docs/lab/moe_bench/COMPARISON.md`)", "",
         "All on the GTX 1080 Ti with Du and the hubs stopped. Ollama rows run through Ollama's own engine; GGUF rows run through llama-server with expert offload (Qwen3-Coder ncmoe 26, gpt-oss ncmoe 8, Gemma-26B 20, Qwen3.6-35B 30, dense models fully on GPU). Pursuits baseline 0.855; the recall pair is advances-recall / not-advance-recall.", "",
         comp, "", "## D. Voice and deliberation, blind-graded (`docs/lab/moe_bench/voice/VOICE_COMPARISON.md`)", "", voice, "", efi_part, foot]
txt = "\n".join(parts).replace(", F-5578-ish", "")
(RV / "benchmark_report_2026-11-23.md").write_text(txt, encoding="utf-8")
print(len(txt), "chars,", txt.count("\n"), "lines;", "mat rows", len(mat), "ph3 rows", len(ph3))
