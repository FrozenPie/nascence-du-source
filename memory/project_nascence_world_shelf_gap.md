---
name: project-nascence-world-shelf-gap
description: "World shelf gap (staged 2026-10-30, F-3215/F-3213): Du's world is a New Zealand house, garden, shore and bush, but his 524-book shelf is mostly British/American 1850-1925. Designed only; nothing downloaded; founder approval needed per title."
metadata:
  type: project
---

Plan: `docs/staged/world_shelf_gap.md` (DESIGNED, DRAFT 2026-10-30).

- Gap: specific-to-his-world topics have almost no book behind them, so the librarian answers "no stack" and questions stay open or get filled by invention (F-3213).
- Coverage measured in F-3215.
- Needed first: a shelve-only importer (fetch, strip boilerplate, save to `data/books/`, touch nothing else, 3 s between requests). Do not use `scripts/gutenberg.py fetch` for bulk fills, because it changes Du's current book.
- Next: founder decision on whether to assign Buller vol 1 now; read librarian_log after the next restart.
