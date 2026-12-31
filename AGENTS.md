This is a Blood package (`package.blood` + `.blood` files under `src/`).
Run `blood guide` for syntax/laws, `blood guide std` for typed stdlib signatures, and `blood guide list` for all topics.
Run `blood check` and `blood test` after edits (both auto-sync disk).

- `docs/how-it-works.md` maps the source; `CONTRIBUTING.md` has the conventions.
- One folder under `src/` is one namespace. Moving a definition between files of a folder needs no other edits.
- After changing `src/engine/` or `src/quant/`, run `scripts/verify/compare.py MODEL plain question` if the model is available.
- Compare speeds only with `scripts/verify/benchmark.py`, which alternates builds. Separate runs differ by tens of percent.
- Do not edit `src/quant/grids.blood` or `testdata/` by hand; `scripts/generate/` writes them.

`memory/` is the project's Obsidian vault. Read `memory/_CLAUDE.md` and `memory/index.md` for decisions and findings, and record new ones there.
