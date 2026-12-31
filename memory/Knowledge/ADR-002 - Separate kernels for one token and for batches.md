---
date: 2026-12-31
type: adr
tags:
  - adr
  - decision
  - performance
ai-first: true
decision: One token uses kernels that decode straight into the dot product; batches decode once per row.
status: superseded
related-projects: ["[[Projects/bloody-qwen]]"]
relations:
  depends_on:
    - "[[Knowledge/ADR-001 - Decode every quant type to one kernel]]"
applies-when:
  - "optimizing decode or prompt speed"
  - "a kernel benchmark shows a surprising gain"
---

# ADR-002 - Separate kernels for one token and for batches

## For future agent

The batch half of this decision was replaced by [[Knowledge/ADR-004 - Interleave batches into 512-bit tiles]]; the single-token half still holds. It explains the fused kernels in `kernel_one.blood` and records two rewrites that did not help. Read it before optimizing, to avoid repeating them. Measured on 2026-12-31 on a noisy shared host.

## Decision

`n == 1` uses `q8_row`, `q45_row`, `q6_row` and `book_row`, which never store a decoded block. They are up to twice as fast as storing and reloading.

## Tried and rejected

- **Offset activations** (`x + 128` as unsigned, signed weights): no gain at 16 tokens and slower at 2 to 4, which is what experts see. This holds for one dot product per token only.
- **Two accumulators** in the Q4, Q5, Q6 and IQ kernels: no gain. In Q8_0 it gave 38% and was kept.

## Lesson

The host's speed varies by 20% or more between runs. Compare two builds only by alternating them.

Part of [[Projects/bloody-qwen]].
