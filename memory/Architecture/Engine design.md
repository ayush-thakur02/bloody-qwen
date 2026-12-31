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

This note explains how the bloody-qwen source files fit together and which invariants the kernels rely on. Read it before editing `quant.blood` or `engine.blood`. It describes the code as of 2026-12-31.

## Problem

Run a 35B mixture-of-experts model on a small CPU machine (developed on 4 vCPUs and 16 GB of RAM), where the 24 GB file does not fit in memory.

## Design

- **Weights** stay memory-mapped. Small float tensors (norms, router, convolutions) are copied to floats at load.
- **`Acts`** holds activations as `i8` with one scale per 32 values and scaled sums per 16. Block `k` of row `t` is stored at `k * n + t`, so a batch walks memory in order.
- **`mul_rows`** computes `out[r * n + t] = w[r] . a[t]` for consecutive rows. `n == 1` goes to fused kernels; larger `n` decodes each block once.
- **`eval`** runs at most 256 tokens through 40 layers. `State` holds the position, token history, recurrent memories, convolution history and KV vectors.
- **Parallelism** is `std.tasks.par_for_chunks_mut` over output rows, attention heads or experts. A dispatch costs about 11 us (measured 2026-12-31), so chunks must be bigger than that.

## Tradeoffs

- Token-wise and batched runs differ in the last float bits because they sum in a different order. The model can amplify that in unlikely tokens; see [[Debugging/Tail logprobs differ between batch sizes]].

## Adding a weight type

1. Add its size to `block_bytes` and a decoder to `decode`.
2. Optionally add a fused row kernel.
3. Add a real block of it to `testdata/blocks.bin`; the golden test covers decode, single and batched products.

Related: [[Projects/bloody-qwen]], [[Knowledge/ADR-001 - Decode every quant type to one kernel]].
