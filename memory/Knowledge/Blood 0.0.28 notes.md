---
date: 2026-12-31
type: concept
tags:
  - concept
  - blood
  - language
ai-first: true
related-projects: ["[[Projects/bloody-qwen]]"]
confidence: high
sources:
  - "https://github.com/anomalyco/blood"
applies-when:
  - "writing or fixing Blood code"
  - "a Blood build is unexpectedly slow"
  - "upgrading the Blood toolchain"
---

# Blood 0.0.28 notes

## For future agent

This note collects Blood language and standard-library behavior that cost time while building bloody-qwen. It applies to release 0.0.28 as of 2026-12-31; newer releases may differ, and the repository's main branch already did.

- Look names up with `blood map --sig 'std.<glob>'` inside a package. The GitHub main branch has functions the release lacks.
- SIMD: no bit casts between lane types, no `f32x16`, no prefetch. `u8x32.usdot` compiles to `vpdpbusd` only with `BLOOD_CPU=native`.
- `match` cannot give a mutable view. Use separate vectors instead of an enum of states you need to change.
- A closure that captures cannot be stored in a variable; pass it straight to the call.
- Linear values need `defer` right after creation, or any later `?` is rejected.
- `dbg` is stripped from release builds. `assert` is not.
- A `catch` that sees several error types can print only those with their own arm.
- With no prefetch, a loop reading one word per cache line before decoding (`pull` in `quant.blood`) raised single-thread speed on uncached weights by up to about 50% (5.4 to 8.3 Gmac/s on Q5_K).

Source: https://github.com/anomalyco/blood (as of 2026-12-31) and measurements in [[Dev Logs/2026-12-31 - bloody-qwen]]. Used by [[Projects/bloody-qwen]].
