#!/usr/bin/env python3
"""Compares token ids with llama.cpp's `llama-tokenize` on files and random Unicode text.

    scripts/verify/tokenizer.py MODEL.gguf path/to/llama-tokenize [FILE ...]
"""
import argparse, pathlib, random, re, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
# Scripts, symbols and spaces whose boundaries the split pattern cares about.
RANGES = [(9, 14), (32, 127), (32, 127), (0xA0, 0x250), (0x300, 0x370), (0x400, 0x500), (0x600, 0x700), (0x900, 0x980), (0xE00, 0xE80),
          (0x2000, 0x2070), (0x3000, 0x3100), (0x4E00, 0x9000), (0x1F300, 0x1F700), (32, 33), (10, 11)]

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("model")
p.add_argument("llama_tokenize")
p.add_argument("files", nargs="*")
p.add_argument("--exe", default=str(ROOT / "bloody-qwen"))
p.add_argument("--seed", type=int, default=1)
a = p.parse_args()
rng = random.Random(a.seed)
text = "".join(pathlib.Path(f).read_text() for f in a.files)
for _ in range(4000):
    lo, hi = rng.choice(RANGES)
    text += "".join(chr(rng.randrange(lo, hi)) for _ in range(rng.randint(1, 5)))
text = text.replace("\0", "")
with tempfile.NamedTemporaryFile("w", newline="", encoding="utf-8") as f:
    f.write(text)
    f.flush()
    ref = subprocess.run([a.llama_tokenize, "-m", a.model, "-f", f.name, "--ids", "--no-escape", "--no-bos", "--log-disable"], capture_output=True, text=True, check=True)
theirs = [int(x) for x in re.findall(r"\d+", ref.stdout)]
ours = [int(x) for x in subprocess.run([a.exe, "tokenize", "--model", a.model], input=text.encode(), capture_output=True, check=True).stdout.split()]
print(f"{len(text)} characters: {len(ours)} ids here, {len(theirs)} from llama.cpp")
if ours != theirs:
    at = next((i for i, (x, y) in enumerate(zip(ours, theirs)) if x != y), min(len(ours), len(theirs)))
    sys.exit(f"first difference at id {at}: {ours[max(at - 2, 0):at + 5]} here, {theirs[max(at - 2, 0):at + 5]} there")
print("equal")
