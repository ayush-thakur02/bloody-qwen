---
date: 2026-12-31
type: adr
tags:
  - adr
  - decision
  - performance
ai-first: true
decision: Batches of 6 or more tokens are interleaved so one instruction multiplies 4 weights by 16 tokens.
status: accepted
related-projects: ["[[Projects/bloody-qwen]]"]
relations:
  supersedes:
    - "[[Knowledge/ADR-002 - Separate kernels for one token and for batches]]"
applies-when:
  - "optimizing prompt speed"
  - "changing the layout of quantized activations"
  - "choosing between 256-bit and 512-bit kernels"
---

# ADR-004 - Interleave batches into 512-bit tiles

## For future agent

This decision explains `kernel_tiled.blood`, the kernel that prompts spend most of their time in. It replaces the batch half of ADR-002; the single-token half still holds. Measured on 2026-12-31.

## Context

One dot product per token cannot use the CPU well: it adds across lanes and converts to float for every token. Kernels reached 31 to 37 Gmac/s per thread.

## Decision

- 4 weights are repeated over a 64-byte register and multiplied by the same 4 inputs of 16 tokens.
- Activations get +128 to be unsigned, and weights are signed. The offset is subtracted once per 32 weights, so its cost is shared by all tokens. ADR-002 rejected this offset for dot products, where it is not shared.
- Scales sit inside the tile, and tiles are `@align(64)` structs with fixed arrays. That removes bounds checks and split cache lines.
- 2 to 5 tokens use one dot product per token on a block decoded once.

## Results

| Kernel, Gmac/s | One thread alone | All 4 busy, summed |
|---|---|---|
| 256-bit tiles, 64 tokens | 73 to 84 | 150 to 227 |
| 512-bit tiles, 64 tokens | 85 to 107 | 192 to 273 |

End to end, 512-bit tiles were 8 to 9% faster than 256-bit ones.

## Tried and rejected

- 512-bit without alignment and with half-empty groups: no gain. A half-width path for 8 or fewer tokens fixed the second part.
- `madvise(WILLNEED)`: no effect on cold starts. Touching all pages first: slower for short prompts (16.5 s against 8.1 s), because it waits for weights that are never used.

Part of [[Projects/bloody-qwen]]. The layout is described in `docs/quantization.md`.
