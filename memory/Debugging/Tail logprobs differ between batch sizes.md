---
date: 2026-12-31
type: debug
tags:
  - debug
  - numerics
ai-first: true
project: "[[Projects/bloody-qwen]]"
status: resolved
applies-when:
  - "logprobs differ from llama.cpp or between batch sizes"
  - "checking a numerical change to the engine"
---

# Bug - Tail logprobs differ between batch sizes

## For future agent

This note covers a suspected bug that turned out to be the model amplifying rounding. Use it to judge whether a logprob difference is real. Resolved 2026-12-31.

## Symptom

For "What is the capital of France?", llama.cpp gave token 561 a logprob of -3.96 at the first step, and bloody-qwen gave less than -12. Batch size 1 also differed from 64 by about 2 for unlikely tokens.

## Investigation

- Batches of 7 and 64 agreed bit for bit.
- Both expert code paths agreed within 1e-5 on the same input.
- Scaling the expert output by 1.0000002 moved unlikely tokens by 2 to 3.
- llama.cpp with micro-batch 5 instead of 512 put token 561 below -13.25, agreeing with bloody-qwen.

## Root Cause

Rounding, amplified by the model. Likely tokens are stable (confidence: high); which layer amplifies is unknown.

## Fix

None needed. Judge changes by the top token and by logprobs of likely tokens over many steps, as in [[Knowledge/Verification against llama.cpp]]. Part of [[Projects/bloody-qwen]].
