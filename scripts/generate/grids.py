#!/usr/bin/env python3
"""Regenerates src/quant/grids.blood from ggml's source.

    scripts/generate/grids.py path/to/llama.cpp/ggml/src/ggml-common.h
"""
import pathlib, re, sys

TABLES = [("iq2xxs_grid", 64, "IQ2XXS"), ("iq2xs_grid", 64, "IQ2XS"), ("iq2s_grid", 64, "IQ2S"), ("iq3xxs_grid", 32, "IQ3XXS"), ("iq3s_grid", 32, "IQ3S")]
if len(sys.argv) != 2:
    sys.exit(__doc__)
src = pathlib.Path(sys.argv[1]).read_text()
out = ["/// Codebook tables of the IQ quant family, as little-endian packed bytes.", "///",
       "/// Data taken from ggml (`ggml-common.h` / `ggml-quants.c`), MIT licensed; see THIRD-PARTY-NOTICES.md.",
       "namespace bloody_qwen.quant.grids", ""]
for name, bits, ours in TABLES:
    m = re.search(rf"GGML_TABLE_BEGIN\(uint{bits}_t, {name}, (\d+)\)(.*?)GGML_TABLE_END", src, re.S)
    values = re.findall(r"0x[0-9a-fA-F]+", m[2])
    assert len(values) == int(m[1]), name
    out.append(f"pub const {ours}: [u{bits}; {len(values)}] = [")
    out += ["    " + ", ".join(values[i:i + 4]) + "," for i in range(0, len(values), 4)]
    out += ["]", ""]
path = pathlib.Path(__file__).resolve().parents[2] / "src/quant/grids.blood"
path.write_text("\n".join(out))
print(path)
