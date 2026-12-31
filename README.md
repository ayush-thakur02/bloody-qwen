# bloody-qwen

Run **Qwen4-35B-A3B**, a 35-billion-parameter language model, on an ordinary computer's CPU.

The whole inference engine is written in [Blood](https://github.com/anomalyco/blood). It reads quantized GGUF files and uses no C, BLAS or ggml.

```
$ ./bloody-qwen chat --model models/Qwen4-35B-A3B-UD-IQ2_XXS-00001-of-00002.gguf -p "What is the capital of France? Answer in one sentence."
The capital of France is Paris.
```

## Quick start

You need Linux on an x86-64 CPU, 16 GB of RAM and 24 GB of disk space.

**1. Install Blood** (version 0.0.28):

```bash
curl -fsSL https://blood-lang.org/install.sh | sh
```

**2. Build** the program for your CPU:

```bash
scripts/build.sh
```

**3. Download the model** (24 GB; run it again to resume):

```bash
scripts/download-model.sh
```

**4. Chat.** Type a message per line and end with Ctrl-D:

```bash
./bloody-qwen chat --model models/Qwen4-35B-A3B-UD-IQ2_XXS-00001-of-00002.gguf
```

[Getting started](docs/getting-started.md) explains each step.

## Performance

On 4 virtual CPUs of a 2.3 GHz Xeon, with 2-bit weights and a 512-token prompt:

| | Reading the prompt | Writing the reply |
|---|---|---|
| **bloody-qwen** | **29.7 tokens/s** | **4.0 tokens/s** |
| llama.cpp | 33.4 tokens/s | 4.8 tokens/s |

llama.cpp is still ahead; it uses the CPU's matrix instructions (AMX), which Blood 0.0.28 does not offer. The likeliest next token was the same as llama.cpp's in 133 of 133 comparisons. See [Performance](docs/performance.md) for the method.

## Documentation

| To | Read |
|---|---|
| Install and run it | [Getting started](docs/getting-started.md) |
| Look up a command or option | [Usage](docs/usage.md) |
| Fix a problem | [Troubleshooting](docs/troubleshooting.md) |
| Understand the code | [How it works](docs/how-it-works.md), then [Quantization and kernels](docs/quantization.md) |
| Judge speed and accuracy | [Performance](docs/performance.md) |
| Check a change | [Testing](docs/testing.md) and [Contributing](CONTRIBUTING.md) |

## Repository layout

```
src/            the engine, in Blood
  main.blood      command-line options
  cli/            one file per command: chat, eval, tokenize
  chat/           chat format, conversation loop, sampling
  text/           tokenizer
  engine/         the model's forward pass, one file per kind of block
  model/          reading GGUF files
  quant/          weight formats and integer kernels
  math/           float functions
docs/           the pages listed above
scripts/        build.sh, download-model.sh
  verify/         comparisons with llama.cpp, benchmark
  generate/       writes generated tables and test data
testdata/       real weight blocks, recorded llama.cpp output
memory/         decisions, findings and logs, as an Obsidian vault
```

## Limits

- It runs only Qwen4-35B-A3B, and only its text part.
- It holds one conversation at a time and has no server.
- Only x86-64 Linux has been tested.

## License

This repository has no license yet, so by default all rights are reserved. The codebook tables come from ggml under
the MIT license; see [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md). The model has its own license.
