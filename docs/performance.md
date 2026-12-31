# Performance

## Speed

Measured on 4 virtual CPUs of a 2.3 GHz Xeon with AVX-512 and 16 GB of RAM, using `UD-IQ2_XXS`. Prompt of 512 tokens, 24 generated tokens,
weights already in memory. The programs took turns for four rounds; the table shows medians.

| | Prompt | Generation |
|---|---|---|
| bloody-qwen | 29.7 tokens/s | 4.0 tokens/s |
| bloody-qwen, first version | 17.5 tokens/s | 4.4 tokens/s |
| llama.cpp `f1abd29` | 33.4 tokens/s | 4.8 tokens/s |

Generation did not change between the two versions: in three further alternating runs of generation alone, the new one
reached 4.8 tokens/s and the first one 4.5, which is within the noise. llama.cpp uses the CPU's matrix instructions (AMX),
which Blood 0.0.28 does not offer. The computer was shared with others, and single runs varied: bloody-qwen read the prompt at 27 to 34 tokens/s and generated at 3.2 to 4.8, llama.cpp at 33 to 35 and 4.3 to 5.1.

Prompts longer than 2048 tokens are read more slowly, because the attention index then has to choose for every token.
The 2588-token test prompt averaged about 22 tokens/s.

### Portable builds

A `--portable` build cannot use VNNI. It read a 128-token prompt at 12 tokens/s and generated 3.6 tokens/s (one run).

## Where the time goes

**Prompts** are limited by arithmetic. About two thirds of the time is spent in the [tiled kernel](quantization.md#three-kernels), split about evenly
between the experts and everything else. Larger batches help because more tokens share the decoding of a weight.

**Generation** reads about 2 GB of weights for every token. Experts take about 40% of the time: their weights are looked up in
codebooks, which costs far more than multiplying them. The rest is mostly waiting for memory.

## Agreement with llama.cpp

Both engines got the same tokens, following llama.cpp's choices:

| Case | Prompt tokens | Same best token | Mean gap in log-probability |
|---|---|---|---|
| `plain` | 4 | 24 of 24 | 0.12 |
| `question` | 35 | 8 of 8 | 1.09 |
| `code` | 37 | 48 of 48 | 0.09 |
| `reasoning` | 31 | 48 of 48 | 0.07 |
| `long` | 2588 | 5 of 5 | 0.00 |

[Testing](testing.md#comparing-with-llamacpp) explains the cases and why `question` has a large gap.

The tokenizer gave the same ids as llama.cpp on 180,000 characters of code, Chinese and random Unicode (76,372 ids).

## Getting the best speed

- Build with `scripts/build.sh` on the computer you will use.
- Keep at least 13 GB of memory available, or weights are read from disk again and again.
- Close other programs. All CPUs are used by default.
- If the first run after a restart matters, [read the file beforehand](troubleshooting.md#it-is-slow).

## Measuring a change

Keep the old program, build the new one, and let them take turns:

```bash
cp bloody-qwen /tmp/old-build
```

```bash
scripts/build.sh
```

```bash
scripts/verify/benchmark.py models/Qwen4-35B-A3B-UD-IQ2_XXS-00001-of-00002.gguf --exe ./bloody-qwen --exe /tmp/old-build
```

Do not compare with numbers from an earlier run. On a shared computer the same program can differ by 40% within an hour.
Add `--llama path/to/llama-server` to include llama.cpp.
