---
date: 2026-12-31
type: concept
tags:
  - concept
  - testing
  - performance
ai-first: true
related-projects: ["[[Projects/bloody-qwen]]"]
confidence: high
sources:
  - "https://github.com/ggml-org/llama.cpp"
applies-when:
  - "checking that an engine change did not break the output"
  - "asking how fast bloody-qwen is compared with llama.cpp"
---

# Verification against llama.cpp

## For future agent

This note records how bloody-qwen was compared with llama.cpp and what came out. All numbers are from 2026-12-31 on a shared 4-vCPU Xeon with the UD-IQ2_XXS file and will age with either engine.

## Method

1. Ask llama.cpp's server for a greedy run with the top 10 log-probabilities.
2. Run `bloody-qwen eval --tokens <prompt ids> --follow <llama.cpp's output ids> -n <steps>`.
3. Compare the best token at each step, then log-probabilities of likely tokens.

`scripts/verify/compare.py` does steps 2 and 3 with recorded llama.cpp output from `testdata/reference/`; `docs/testing.md` explains it.

## Results (as of 2026-12-31, llama.cpp f1abd29)

- Best token equal in 133 of 133 steps over five cases with the tiled kernels. The first version had 132; its miss was a tie within 0.025.
- One case has 2588 prompt tokens, so it exercises sparse attention.
- Tokenizer: 76,372 of 76,372 ids equal on mixed fuzz text. Pass `--no-escape` to `llama-tokenize`, or it rewrites `\n` in the file.
- Speed, medians of four alternating rounds with a 512-token prompt: prompts 29.7 tokens/s (first version 17.5, llama.cpp 33.4), generation 4.0 (4.4 and 4.8). Generation alone was equal in both versions. llama.cpp loads part of the weights into an AMX buffer on this CPU; that this explains the gap is likely but was not isolated (confidence: medium).

See [[Debugging/Tail logprobs differ between batch sizes]] before worrying about unlikely tokens. Part of [[Projects/bloody-qwen]].
