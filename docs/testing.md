# Testing

There are two levels: unit tests, which need nothing but Blood, and comparisons with llama.cpp, which need the model.

## Unit tests

```bash
blood test
```

They finish in seconds and cover:

- **Every weight type**, decoded from real blocks of the model file and compared with ggml's own decoder.
- **Every kernel**: batches of 3 to 130 tokens must give the same products as single tokens.
- The tokenizer's split pattern, Unicode classes, sampler, float functions and file names.

Tests stand next to the code they check. Their data is in `testdata/`.

## Comparing with llama.cpp

Unit tests cannot tell whether the model is right as a whole. For that, `testdata/reference/` holds recorded llama.cpp runs. This
feeds the same tokens to bloody-qwen and compares the predictions:

```bash
scripts/verify/compare.py models/Qwen4-35B-A3B-UD-IQ2_XXS-00001-of-00002.gguf
```

All cases take about five minutes. Name some to run only those, for example `plain question`:

| Case | Prompt tokens | What it exercises |
|---|---|---|
| `plain` | 4 | Generation, one token at a time |
| `question` | 35 | Chat format |
| `code` | 37 | Longer generation |
| `reasoning` | 31 | Reasoning mode |
| `long` | 2588 | Full batches, and the attention index beyond 2048 tokens |

The script fails if the best token differs where llama.cpp was not close to a tie. The last results are in [Performance](performance.md#agreement-with-llamacpp).

**Reading the gap.** The mean gap is the average difference in log-probability among likely tokens. Up to about 1 is normal
for `question`, whose answer the model is so sure of that alternatives are determined by rounding. llama.cpp shows gaps as large
when it runs the same text with another batch size.

## Tokenizer

This needs `llama-tokenize` from a llama.cpp build. It compares token ids on random Unicode text and any files you name:

```bash
scripts/verify/tokenizer.py models/Qwen4-35B-A3B-UD-IQ2_XXS-00001-of-00002.gguf path/to/llama-tokenize README.md
```

## Recording new cases

`scripts/verify/record.py` asks a running `llama-server` and saves the answer as a new case. Its header explains how.

## Regenerating data

| Script | Writes |
|---|---|
| `scripts/generate/grids.py` | `src/quant/grids.blood`, from ggml's source |
| `scripts/generate/blocks.py` | `testdata/blocks.bin`, from a model file |
