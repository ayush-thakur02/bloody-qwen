---
date: 2026-12-31
type: concept
tags:
  - concept
  - qwen4
  - model
ai-first: true
related-projects: ["[[Projects/bloody-qwen]]"]
confidence: high
sources:
  - "https://github.com/ggml-org/llama.cpp"
  - "https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF"
applies-when:
  - "implementing or porting Qwen4"
  - "asking why Qwen4 state cannot be rolled back"
  - "reading a qwen4exp GGUF file"
---

# Qwen4-35B-A3B architecture

## For future agent

This note lists the exact forward-pass rules of Qwen4-35B-A3B as implemented in bloody-qwen. They were read on 2026-12-31 from the Hugging Face `modeling_qwen4_moe.py` and llama.cpp's `qwen4exp` code, and confirmed by matching llama.cpp's output.

Sources: https://github.com/ggml-org/llama.cpp (commit f1abd29, as of 2026-12-31) and https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF (as of 2026-12-31).

## Shape

- 40 layers, width 2048, vocabulary 248320. The GGUF counts 41 blocks because one is the multi-token prediction head.
- Every fourth layer is full attention, the rest are gated-delta linear attention.
- No final norm. The output goes through one more stream mixer.

## Streams

The residual is four streams of 2048. The mixer normalizes each, multiplies by a low-rank (256) sigmoid gate and averages them. Block output returns to each stream times `2 * sigmoid(logit)`.

## Gated-delta layers

- 16 key heads and 32 value heads of 128; value head `i` uses key head `i % 16`.
- A causal depthwise convolution of width 4 and SiLU run over q, k and v, then q and k are L2-normalized.
- Per token: `S *= decay`, `delta = beta * (v - k S)`, `S += k delta`, `out = q S / sqrt(128)`.

## Full attention

- 16 heads, 2 key-value heads, head size 256, RoPE on the first 64 dimensions, base 1e7.
- An index scores groups of 4 tokens; the best 512 groups are attended. Up to 2048 tokens everything is.

## Experts and n-grams

- 8 of 256 experts (width 512) with renormalized softmax weights, plus one shared expert with a sigmoid gate.
- Layer 1 adds hashed bigram and trigram rows from a table that is about half of the file.

## Chat format

The first system turn is always `Reasoning effort is set to <off|low|high|xhigh>.`; user system messages are extra turns. Earlier reasoning is kept by default.

Used by [[Architecture/Engine design]] in [[Projects/bloody-qwen]].
