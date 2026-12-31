# Quantization and kernels

A 35-billion-weight model takes 70 GB at 16 bits per weight. The files used here store most weights in 2 to 3 bits.
This page explains how the engine multiplies by such weights without expanding them to floats. The code is in `src/quant/`.

## Weights

Every type packs weights into blocks. The engine always works on **256 weights at a time**. `decode` turns any type into the same form:

```
weight[i] = w[i] * sc[i / 16] - mn[i / 32]
```

`w` holds 8-bit integers, `sc` scales, and `mn` minimums (only `Q4_K` and `Q5_K` have these).

| Type | Bits per weight | How `w` is stored |
|---|---|---|
| `Q8_0` | 8.5 | As is |
| `Q6_K`, `Q5_K`, `Q4_K` | 6.6, 5.5, 4.5 | Packed integers with scales per group (`decode.blood`) |
| `IQ4_NL` | 4.5 | Index into 16 fixed values (`decode.blood`) |
| `IQ3_S`, `IQ3_XXS`, `IQ2_S`, `IQ2_XS`, `IQ2_XXS` | 3.4 to 2.1 | Index into a codebook of 4 or 8 weights at once, plus signs (`codebook.blood`, `grids.blood`) |

## Activations

The other side of each product is quantized as well: every 32 values share one scale and become 8-bit integers. That is `Acts` in `activations.blood`.

Quantizing both sides matters because modern CPUs have an instruction for it (VNNI). It multiplies 64 pairs of bytes and
adds them in fours. It needs one side unsigned, so the kernels add 128 to activations and subtract the effect afterwards.

## Three kernels

`mul_rows` in `multiply.blood` multiplies weight rows by the activations of `n` tokens. Which kernel is fastest depends on `n`,
because decoding a block costs as much as multiplying it by one or two tokens.

| Tokens | File | Idea |
|---|---|---|
| 1 | `kernel_one.blood` | Decode straight into the dot product, never storing the block |
| 2 to 5 | `kernel_few.blood` | Decode once, then one dot product per token |
| 6 or more | `kernel_tiled.blood` | Interleave tokens so that one instruction multiplies 4 weights by 16 tokens |

A single token happens while generating. Large batches happen while reading a prompt. Small ones happen in the experts, where
the tokens of a batch are divided among 256 experts.

### Tiles

In a tile, four consecutive inputs of 16 tokens lie next to each other and fill one 64-byte register:

```
          token 0       token 1             token 15
step 0:  x0 x1 x2 x3 | x0 x1 x2 x3 | ... | x0 x1 x2 x3    times  w0 w1 w2 w3 repeated
step 1:  x4 x5 x6 x7 | x4 x5 x6 x7 | ... | x4 x5 x6 x7    times  w4 w5 w6 w7 repeated
```

After 8 steps the register holds 16 sums, one per token, with no adding across lanes. Scales sit in the same tile, so
the loop reads one continuous piece of memory. Tiles are aligned to 64 bytes; without that, every load
would touch two cache lines. Rows are processed 16 at a time over 64 tokens so that the tiles in use stay in the first-level cache.

### Reading weights ahead

Decoding issues loads too slowly to keep the memory busy, and Blood has no prefetch instruction. `pull` in `multiply.blood` therefore
reads one word of every cache line of the next 16 KB before they are decoded.

## Adding a weight type

1. Add its number and block size to `types.blood`.
2. Write a decoder and call it from `decode`. Batches of two or more tokens now work.
3. For single tokens, `mul_rows_one` falls back to the small-batch kernel. Add a row kernel there if the type is common.
4. In `mul_rows_tiled`, add the type to the right case: with minimums, with one scale per 32 weights, or (the default) with two.
5. Run `scripts/generate/blocks.py` on a model file that contains the type, raise the expected count in `kernels_tests.blood`, and run `blood test`.
