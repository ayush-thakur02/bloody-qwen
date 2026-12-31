# How it works

This page follows a prompt through the program and names the file for each step. Read it before the code.

## From text to reply

```mermaid
flowchart LR
    text[Your text] --> prompt[chat/prompt] --> tok[text/tokenizer] --> fwd[engine/forward]
    files[(GGUF files)] --> loader[model/loader] --> fwd
    fwd --> sampler[chat/sampler] --> out[Reply]
    sampler -- next token --> fwd
```

1. `chat/prompt` wraps your message in the model's chat format.
2. `text/tokenizer` turns it into token ids.
3. `engine/forward` evaluates the ids and returns a score (logit) for every possible next token.
4. `chat/sampler` picks one. It is printed and fed back, until the model ends its turn.

`chat/session` runs this loop.

## Source folders

Each folder is one namespace: files in `src/quant/` belong to `bloody_qwen.quant`. (`quant/grids.blood` is the exception, with a
namespace of its own for its tables.)

| Folder | Contents | Uses |
|---|---|---|
| `main.blood` | Command-line options | `cli` |
| `cli/` | One file per command | `chat`, `engine`, `model`, `text` |
| `chat/` | Chat format, conversation, sampling | `engine`, `model`, `text` |
| `text/` | Tokenizer and Unicode classes | `model` for errors |
| `engine/` | The forward pass, one file per kind of block | `model`, `quant`, `math` |
| `model/` | GGUF files, tensor locations, hyper-parameters | `quant` for type sizes |
| `quant/` | Weight formats and integer kernels | `math` |
| `math/` | Float functions: `exp`, softmax, norms, dot product | |

## The forward pass

`eval` in `engine/forward.blood` is about 40 lines and shows the whole model. It handles up to 512 tokens at once. For each of the 40 layers:

```mermaid
flowchart TB
    s1[4 streams] --> m1[mix into one input] --> a[attention] --> b1[add to the 4 streams]
    b1 --> m2[mix into one input] --> e[experts] --> b2[add to the 4 streams]
```

Qwen4 differs from a standard transformer in five ways, each with its own file:

| File | What is different |
|---|---|
| `mixer.blood` | **Four residual streams.** A small gated network mixes them into each block's input. The block's output is added back to all four, with a strength computed per token and stream. |
| `linear.blood` | **Linear attention** in three of every four layers. Each head keeps a 128 x 128 memory. A token fades it a little, corrects what it recalls for the token's key, and reads it with the token's query. The memory never grows. |
| `attention.blood` | **Indexed full attention** in every fourth layer. A small index scores groups of four tokens, and only the best 512 groups are attended to. Up to 2048 tokens that is everything. |
| `moe.blood` | **Mixture of experts.** Each token uses 8 of 256 experts plus a shared one, so most weights are idle for any one token. |
| `ngram.blood` | **N-gram embeddings.** One layer adds features looked up by hashing the last two and three tokens. This table is about half of the model file. |

## State

`State` in `engine/state.blood` holds what the model remembers. Linear attention folds each token into its memory for good,
so **the engine cannot go back** to an earlier point in a text. Anything that needs this, such as editing a message, has to start over
or copy the state beforehand.

## Memory

Model files are mapped, not loaded: the operating system reads a page when it is first used and drops it when memory runs short.
Only small tensors (norms, router, convolutions) are copied, because they are needed as floats.

## Threads

Work is divided with `std.tasks.par_for_chunks_mut`: by weight rows for large matrices, by expert for the experts, and by
groups of 32 tokens for the mixers. Handing out work costs about 11 microseconds, so pieces need to be larger than that.

## Next

[Quantization](quantization.md) explains the integer kernels, where nearly all time is spent.
