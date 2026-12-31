---
date: 2026-12-31
type: architecture
tags:
  - architecture
  - inference
ai-first: true
project: "[[Projects/bloody-qwen]]"
applies-when:
  - "changing the forward pass or a kernel"
  - "tracking down a wrong logit"
  - "adding a new GGUF weight type"
---

# Engine design

## For future agent

This note explains how the bloody-qwen source files fit together and which invariants the kernels rely on. Read it before editing `src/quant/` or `src/engine/`. For a tour of the folders see `docs/how-it-works.md`. It describes the code as of 2026-12-31.

## Problem

Run a 35B mixture-of-experts model on a small CPU machine (developed on 4 vCPUs and 16 GB of RAM), where the 24 GB file does not fit in memory.

## Design

- **Weights** stay memory-mapped. Small float tensors (norms, router, convolutions) are copied to floats at load.
- **`Acts`** holds activations as `i8` with one scale per 32 values. Up to 5 tokens are plain rows with block `k` of row `t` at `k * n + t`; larger batches are tiles, one per 256 inputs.
- **`mul_rows`** computes `out[r * n + t] = w[r] . a[t]` for consecutive rows. `n == 1` goes to fused kernels, 2 to 5 to one dot product per token, more to tiles ([[Knowledge/ADR-004 - Interleave batches into 512-bit tiles]]).
- **`eval`** runs at most 512 tokens through 40 layers. `State` holds the position, token history, recurrent memories, convolution history and KV vectors.
- **Parallelism** is `std.tasks.par_for_chunks_mut` over output rows, attention heads, experts or, in the stream mixers, chunks of 32 tokens. A dispatch costs about 11 us (measured 2026-12-31), so chunks must be bigger than that.

## Tradeoffs

- Token-wise and batched runs differ in the last float bits because they sum in a different order. The model can amplify that in unlikely tokens; see [[Debugging/Tail logprobs differ between batch sizes]].

## Adding a weight type

1. Add its size to `block_bytes` and a decoder to `decode`.
2. Optionally add a fused row kernel.
3. Add a real block of it to `testdata/blocks.bin`; the golden test covers decode, single and batched products.

Related: [[Projects/bloody-qwen]], [[Knowledge/ADR-001 - Decode every quant type to one kernel]].
