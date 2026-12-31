# Usage

`bloody-qwen` has three commands. Each needs `--model` with the first GGUF file.

| Command | Purpose |
|---|---|
| [`chat`](#chat) | Answer a prompt or hold a conversation |
| [`tokenize`](#tokenize) | Print token ids |
| [`eval`](#eval) | Print the likeliest next tokens, for testing |

`bloody-qwen COMMAND --help` lists all options. The examples below use `$MODEL` for the model's path:

```bash
MODEL=models/Qwen4-35B-A3B-UD-IQ2_XXS-00001-of-00002.gguf
```

## chat

Answer one prompt and exit:

```bash
./bloody-qwen chat --model $MODEL -p "Write a haiku about rain."
```

Hold a conversation. Type one message per line and end with Ctrl-D:

```bash
./bloody-qwen chat --model $MODEL
```

Continue plain text without the chat format:

```bash
./bloody-qwen chat --model $MODEL --raw -p "Once upon a time"
```

The reply goes to standard output. The `>` prompt and the speed report go to standard error, so `> reply.txt` saves only the reply.

| Option | Default | Meaning |
|---|---|---|
| `-p`, `--prompt TEXT` | | Answer this and exit |
| `--system TEXT` | none | Instructions that apply to the whole conversation |
| `--think LEVEL` | `off` | Reasoning before the answer: `off`, `low`, `high` or `xhigh` |
| `-n`, `--limit N` | 1024 | Most tokens per reply |
| `--temp T` | 1.0 | Randomness; 0 always takes the likeliest token |
| `--top-k K` | 20 | Choose among the K likeliest tokens; 0 for all |
| `--top-p P` | 0.95 | Choose among the likeliest tokens that make up this share of probability |
| `--seed N` | from the clock | Repeat the same random choices |
| `--raw` | off | Continue `--prompt` as plain text |

Temperature, top-k and top-p default to the values the model's authors recommend. Reasoning often helps with
mathematics and code, but its tokens count toward `--limit` and take time like any others. The reasoning text is printed too.

## tokenize

```bash
echo -n "Hello, world!" | ./bloody-qwen tokenize --model $MODEL
```

Control tokens such as `<|im_start|>` are recognized. In `chat` they are not, so a message cannot imitate them.

## eval

Prints one line per step with the ten likeliest tokens as `id:log-probability`:

```bash
./bloody-qwen eval --model $MODEL --tokens 760,3841,13477,37550 -n 3
```

| Option | Default | Meaning |
|---|---|---|
| `--tokens IDS` | required | Prompt as comma-separated token ids |
| `-n`, `--count N` | 1 | Steps to run |
| `--follow IDS` | none | Continue with these ids instead of the likeliest ones |
| `--batch N` | 512 | Prompt tokens per batch, at most 512 |

## Model files

A file works if all of these hold:

- It is **Qwen4-35B-A3B** in GGUF format (architecture `qwen4exp`).
- It is split into at most three files.
- Its tensors are `F32`, `F16`, `BF16`, `Q8_0`, `Q4_K`, `Q5_K`, `Q6_K`, `IQ2_XXS`, `IQ2_XS`, `IQ2_S`, `IQ3_XXS`, `IQ3_S` or `IQ4_NL`.

Only Unsloth's `UD-IQ2_XXS` has been tested. A file with other types is rejected at start with the tensor's name.

## Environment variables

| Variable | Used by | Meaning |
|---|---|---|
| `BLOOD_THREADS` | `bloody-qwen` | Number of worker threads (default: all CPUs) |
| `BLOOD_CPU` | `blood build` | `native` tunes the program for this CPU; `scripts/build.sh` sets it |

## Exit codes

0 means success, 1 that the model could not be read, and 2 that an option was wrong.

## Limits

- Text only. The model's image input is not implemented.
- One conversation at a time, and no server.
- Input is not Unicode-normalized. Hugging Face's tokenizer composes accents first (NFC), so decomposed accents give other tokens there.
