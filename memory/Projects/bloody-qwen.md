---
date: 2026-12-31
type: project
tags:
  - project
  - blood
  - inference
ai-first: true
updated: 2026-12-31
status: active
repo: https://github.com/ayush-thakur02/bloody-qwen
applies-when:
  - "adding a feature to the Qwen4 inference engine"
  - "asking what the engine supports or how fast it is"
  - "picking the next task on bloody-qwen"
---

# bloody-qwen

## For future agent

bloody-qwen is a CPU inference engine for Qwen4-35B-A3B in quantized GGUF form, written only in the Blood language. This note holds its goal, state and next steps. Speeds and status are as of 2026-12-31; check the README for newer numbers.

## Overview

The owner asked for "a SLM Inference Engine for Qwen latest model - qwen 4 35b a3b" in Blood, with every piece of inference code written for it and the model run "in quant mode" (confidence: stated). No C, BLAS or ggml is linked.

## Architecture

See [[Architecture/Engine design]] for the code, [[Knowledge/Qwen4-35B-A3B architecture]] for the model and [[Knowledge/Blood 0.0.28 notes]] for the language.

## Key Decisions

- [[Knowledge/ADR-001 - Decode every quant type to one kernel]]
- [[Knowledge/ADR-002 - Separate kernels for one token and for batches]]
- [[Knowledge/ADR-003 - Keep the conversation in recurrent state]]
- [[Knowledge/ADR-004 - Interleave batches into 512-bit tiles]]

## State as of 2026-12-31

- Works: chat, one-shot prompts, raw completion, tokenizer, top-10 `eval`.
- Checked against llama.cpp: [[Knowledge/Verification against llama.cpp]].
- Missing: vision, multi-token prediction head, NFC normalization, server mode, non-x86 testing.

## Next steps

- [x] Speed up prompts.
- [ ] Speed up generation. Experts take about 40% of it, mostly codebook lookups in `kernel_one.blood`.
- [ ] Add software prefetch if a later Blood release exposes it.
- [ ] Choose a license; the repository has none yet.

## Recent Activity

- [[Dev Logs/2026-12-31 - Faster prompts and new layout]]
- [[Dev Logs/2026-12-31 - bloody-qwen]]
