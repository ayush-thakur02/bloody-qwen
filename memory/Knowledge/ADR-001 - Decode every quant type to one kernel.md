---
date: 2026-12-31
type: adr
tags:
  - adr
  - decision
ai-first: true
decision: Every GGUF block type decodes to signed bytes, scales and minimums, then shares the batch kernels.
status: accepted
related-projects: ["[[Projects/bloody-qwen]]"]
applies-when:
  - "adding a GGUF weight type"
  - "wondering why weights are not expanded to floats"
---

# ADR-001 - Decode every quant type to one kernel

## For future agent

This decision explains why bloody-qwen has one batched dot-product kernel for ten weight types. It was made on 2026-12-31 and still holds.

## Context

One UD-IQ2_XXS file mixes Q8_0, Q4_K, Q5_K, Q6_K, five IQ types, IQ4_NL and floats.

## Decision

`decode` writes 256 weights as signed 8-bit integers with a scale per 16 and a minimum per 32. Batch kernels multiply that by 8-bit activations. (Until later on 2026-12-31 magnitudes and signs were stored separately.)

## Consequences

- A new type needs only a decoder.
- Decoding is shared by all tokens of a batch, but it dominates single-token work. That led to [[Knowledge/ADR-002 - Separate kernels for one token and for batches]].

Part of [[Projects/bloody-qwen]].
