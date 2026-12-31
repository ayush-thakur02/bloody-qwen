---
date: 2026-12-31
type: devlog
tags:
  - devlog
  - bloody-qwen
ai-first: true
project: "[[Projects/bloody-qwen]]"
---

# Dev Log - 2026-12-31 - bloody-qwen

## For future agent

This is the log of the session that built the first working version of bloody-qwen. It lists what was done, what went wrong and what is left. Pull it to see why the code looks the way it does.

## What I Worked On

- Installed Blood 0.0.28, read its skill, and wrote the loader, kernels, forward pass, tokenizer, sampler and chat.
- Compared everything with llama.cpp: [[Knowledge/Verification against llama.cpp]].

## Problems Solved

- **Tokenizer split rare words wrongly.** Merge `i` was assumed to make token `256 + i`. Ids do rise with merges, but 197 gaps shift them, so the loader now looks the merged token up.
- **Real speed lagged kernel benchmarks.** Uncached weights stalled the kernels; reading them ahead helped. See [[Knowledge/Blood 0.0.28 notes]].
- **Suspected batch bug.** It was rounding: [[Debugging/Tail logprobs differ between batch sizes]].

## Decisions Made

- [[Knowledge/ADR-001 - Decode every quant type to one kernel]]
- [[Knowledge/ADR-002 - Separate kernels for one token and for batches]]
- [[Knowledge/ADR-003 - Keep the conversation in recurrent state]]

## Next Steps

- [ ] Close the prompt-speed gap to llama.cpp.
- [ ] Choose a license for [[Projects/bloody-qwen]].
