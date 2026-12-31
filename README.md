# bloody-qwen

An inference engine for **Qwen4-35B-A3B**, written entirely in [Blood](https://github.com/anomalyco/blood).
It memory-maps a quantized GGUF file and runs the whole model on the CPU: no C, no BLAS, no ggml.

```
$ bloody-qwen chat --model Qwen4-35B-A3B-UD-IQ2_XXS-00001-of-00002.gguf -p "What is the capital of France? Answer in one sentence."
The capital of France is Paris.
```

## Build

You need Blood 0.0.28. `BLOOD_CPU=native` lets the compiler use VNNI, which the integer kernel depends on for speed.

```bash
BLOOD_CPU=native blood build -o bloody-qwen
```

Binaries built this way only run on CPUs like the one that built them. Leave the variable out for a portable x86-64-v3 build.

## Get a model

Any GGUF of Qwen4-35B-A3B (architecture `qwen4exp`) in one to three split files works if its tensors use these types:
`F32`, `F16`, `BF16`, `Q8_0`, `Q4_K`, `Q5_K`, `Q6_K`, `IQ2_XXS`, `IQ2_XS`, `IQ2_S`, `IQ3_XXS`, `IQ3_S`, `IQ4_NL`.
Development and all measurements below used Unsloth's `UD-IQ2_XXS` (24 GB on disk).
Pass the first file; the others are found by name.

About half of that file is the n-gram embedding table, of which each token reads 16 rows. The rest should fit in
free memory, or every token waits for the disk. 16 GB of RAM is enough for `UD-IQ2_XXS`.

## Use

| Command | What it does |
|---|---|
| `chat --model M -p TEXT` | Answers one prompt |
| `chat --model M` | Holds a conversation, one line per message |
| `chat --model M -p TEXT --raw` | Continues plain text without the chat format |
| `tokenize --model M` | Prints the token ids of standard input |
| `eval --model M --tokens IDS -n N` | Prints the ten best next tokens at each greedy step |

`chat` samples with the model's published defaults (temperature 1.0, top-k 20, top-p 0.95). Change them with
`--temp`, `--top-k`, `--top-p` and `--seed`; `--temp 0` always takes the best token. `--think low|high|xhigh` turns on
reasoning, which is off by default here because it costs many tokens. `BLOOD_THREADS` sets the number of worker threads.

## Results

Measured on 4 vCPUs of a 2.3 GHz Xeon with AVX-512, 16 GB of RAM, using `UD-IQ2_XXS`. llama.cpp (commit `f1abd29`)
ran the same file with 4 threads. The machine was shared, so expect about 10% variation.

**Speed**, mean of five alternating runs, 256-token prompt and 24 generated tokens:

| | Prompt | Generation |
|---|---|---|
| bloody-qwen | 15.7 tokens/s | 4.2 tokens/s |
| llama.cpp | 27.8 tokens/s | 4.4 tokens/s |

llama.cpp is much faster on prompts. It uses the CPU's AMX tile instructions there, which Blood 0.0.28 does not offer.

**Agreement.** Both engines were fed the same tokens, following llama.cpp's greedy output:

| Case | Prompt tokens | Same best token |
|---|---|---|
| Plain text | 4 | 24 of 24 |
| Short question | 35 | 8 of 8 |
| Code | 37 | 48 of 48 |
| Reasoning | 31 | 47 of 48 |
| Fact at the start of a long document | 2588 | 5 of 5 |

The one difference was a near tie (0.025 apart in log-probability). Unlikely tokens can differ by several units, but
they also do between two llama.cpp runs with different batch sizes. The tokenizer produced the same 76,372 ids as
llama.cpp on 180,000 characters of code, Chinese text and random Unicode.

## How it works

| File | Contents |
|---|---|
| `quant.blood`, `grids.blood` | Decoders for each block type and the `u8 x i8` dot-product kernels |
| `nn.blood` | Float kernels: `exp`, sigmoid, SiLU, RMS norm, softmax |
| `model.blood` | GGUF metadata, tensor lookup and shape checks |
| `engine.blood` | The forward pass and its state |
| `tokenizer.blood`, `unicode.blood` | Byte-level BPE with Qwen's split pattern |
| `sampler.blood`, `chat.blood`, `main.blood` | Sampling, chat format, command line |

Qwen4 differs from a standard transformer in ways that shape `engine.blood`:

- **Four residual streams.** Before each block a small gated mixer merges them into one input; the block's output is added back to all four with learned weights.
- **Recurrent layers.** Three of every four layers are gated-delta linear attention, whose state has a fixed size. Text already read cannot be rolled back.
- **Sparse full attention.** Every fourth layer scores groups of four tokens with a small index and attends to the best 512 groups. Up to 2048 tokens it attends to everything.
- **Mixture of experts.** 8 of 256 experts run per token, plus a shared one.
- **N-gram embeddings.** Layer 1 adds hashed bigram and trigram features from the large table.

Activations are quantized to 8 bits per group of 32, so weights are never expanded to floats. Prompts run in batches of
up to 256 tokens that decode each weight block once. Single tokens use separate kernels that decode straight into the dot product.

## Limits

- Text only: the vision encoder and the multi-token prediction head are not implemented.
- Input is not Unicode-normalized. Hugging Face's tokenizer applies NFC first, so decomposed accents tokenize differently there. llama.cpp does not normalize either.
- x86-64 is the only platform tested.
- One conversation at a time; there is no server.

## Tests

```bash
blood test --engine native
```

These cover the kernels against blocks taken from the real model file, the tokenizer's split pattern and the sampler.
They do not need the model. The comparisons under Results were run by hand with `eval` and `tokenize`.

`memory/` is an Obsidian vault with design decisions, findings and the development log.

## Licenses

Codebook tables come from ggml (MIT); see [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md). The model has its own license.
This repository does not have a license yet.
