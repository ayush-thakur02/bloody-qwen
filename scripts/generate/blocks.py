#!/usr/bin/env python3
"""Regenerates testdata/blocks.bin: one real 256-weight block of every type in a model file, with
the floats that ggml's Python codec decodes it to. Needs numpy.

    scripts/generate/blocks.py path/to/llama.cpp/gguf-py MODEL.gguf

Layout: 256 activations, then per type its number, its size, the packed block and 256 floats.
"""
import pathlib, struct, sys

if len(sys.argv) != 3:
    sys.exit(__doc__)
sys.path.insert(0, sys.argv[1])
import numpy as np
from gguf import GGUFReader
from gguf.constants import GGML_QUANT_SIZES, GGMLQuantizationType
from gguf.quants import dequantize

blocks = {}
for t in GGUFReader(sys.argv[2]).tensors:
    ty = GGMLQuantizationType(t.tensor_type)
    if ty in blocks or ty == GGMLQuantizationType.F32:
        continue
    weights, size = GGML_QUANT_SIZES[ty]
    n = 256 // weights * size
    raw = np.asarray(t.data).view(np.uint8).reshape(-1)
    at = raw.size // n // 2 * n  # from the middle, away from any special rows at the start
    packed = raw[at:at + n].copy()
    blocks[ty] = packed, dequantize(packed.reshape(1, -1), ty).astype("<f4").reshape(-1)
path = pathlib.Path(__file__).resolve().parents[2] / "testdata/blocks.bin"
with path.open("wb") as f:
    f.write(np.random.default_rng(1).normal(size=256).astype("<f4").tobytes())
    for ty, (packed, floats) in sorted(blocks.items()):
        f.write(struct.pack("<II", ty, packed.size) + packed.tobytes() + floats.tobytes())
print(path, [t.name for t in sorted(blocks)])
