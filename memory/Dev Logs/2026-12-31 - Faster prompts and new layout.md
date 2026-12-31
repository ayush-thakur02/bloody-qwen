---
date: 2026-12-31
type: devlog
tags:
  - devlog
  - bloody-qwen
ai-first: true
project: "[[Projects/bloody-qwen]]"
---

# Dev Log - 2026-12-31 - Faster prompts and new layout

## For future agent

This is the log of the second session on bloody-qwen. The owner asked to "make it faster", restructure the repository so that anyone can understand and use it, and write docs. It lists what was done, what misled and what is left.

## What I Worked On

- Tiled batch kernels: [[Knowledge/ADR-004 - Interleave batches into 512-bit tiles]].
- Parallel versions of steps that ran on one thread: quantizing activations, transposing, mixing streams, summing experts. The mixers alone spent 4.2 s of a 512-token prompt on what is 0.2 s of arithmetic.
- `src/` with one folder per namespace, `docs/`, `scripts/` and recorded llama.cpp output in `testdata/reference/`.
- Result: prompts went from 17.5 to 29.7 tokens/s; generation stayed the same. Numbers are in [[Knowledge/Verification against llama.cpp]].

## Problems Solved

- **Which part is slow?** The machine has no `perf`. A small `LD_PRELOAD` library with a `SIGPROF` timer and `blood build --symbols` gave a profile.
- **Kernels ran at half speed with 4 threads.** Four busy threads get about half the speed per thread that one gets, most likely because they share physical cores (confidence: medium). Measure kernels with all threads busy.

## Next Steps

- [ ] Speed up generation, which did not change.
- [ ] Choose a license for [[Projects/bloody-qwen]].
