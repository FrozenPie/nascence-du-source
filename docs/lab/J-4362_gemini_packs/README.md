# J-4362 Gemini packs (D-0838 extension)

Paste ONE whole .md file (not _maps.json) into a fresh Gemini chat, no other context. Save the reply as a text file, then ingest:

    python docs/lab/J-4362_ingest_gemini.py J-3400 reply.txt   (also J-3717, J-4111, J-4129, J-4149)

Output is written next to the sheet under docs/lab/ as *_gemini* files with provenance model-labelled (gemini), plus an agreement/kappa read against the first labeller.
Packs contain no first labels, keys, shadow verdicts or the dreamer's own unresolved_core self-report.
