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
- SIMD: no bit casts between lane types, no `f32x16`, no prefetch. `u8x32.usdot` and `u8x64.usdot` compile to `vpdpbusd` only with `BLOOD_CPU=native`. `i32x16` has no `to_f32`; go through `to_array` and two `i32x8`, which compiles well.
- `match` cannot give a mutable view. Use separate vectors instead of an enum of states you need to change.
- A closure that captures cannot be stored in a variable; pass it straight to the call.
- Linear values need `defer` right after creation, or any later `?` is rejected.
- `dbg` is stripped from release builds. `assert` is not.
- `Vec<T>` of a `@align(64)` struct is aligned. Fixed arrays inside it need no bounds checks at constant offsets.
- `src: "src"` in `package.blood` works. A namespace may span files, also for `priv` functions, but a `priv` associated function such as `Tile.of` is not found from another file. Tests must lie under `src`.
- Named constants work as `match` patterns.
- Benchmarks with literal offsets let the compiler drop bounds checks, which looked like a 12% regression in the real code. Compare disassembly before believing such a gap.
- A `catch` that sees several error types can print only those with their own arm.
- With no prefetch, a loop reading one word per cache line before decoding (`pull` in `src/quant/multiply.blood`) raised single-thread speed on uncached weights by up to about 50% (5.4 to 8.3 Gmac/s on Q5_K).

Source: https://github.com/anomalyco/blood (as of 2026-12-31) and measurements in [[Dev Logs/2026-12-31 - bloody-qwen]]. Used by [[Projects/bloody-qwen]].
