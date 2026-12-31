#!/usr/bin/env python3
"""Compares bloody-qwen with recorded llama.cpp output.

Both engines get the same tokens, following llama.cpp's greedy choices. For each case this prints
how often the best token agrees and how far the log-probabilities of likely tokens are apart.

    scripts/verify/compare.py MODEL.gguf                 # all cases, about five minutes
    scripts/verify/compare.py MODEL.gguf plain question  # some of them
"""
import argparse, json, pathlib, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
REFERENCE = ROOT / "testdata/reference"
LIKELY = -5.0  # log-probability from which a difference says something about the engine


def run(exe, model, case):
    ids = lambda xs: ",".join(map(str, xs))
    r = subprocess.run(
        [exe, "eval", "--model", model, "--tokens", ids(case["tokens"]), "--follow", ids(case["out"]), "-n", str(len(case["top"]))],
        capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr.strip() or f"{exe} failed with {r.returncode}")
    pairs = lambda line: [(int(i), float(p)) for i, p in (x.split(":") for x in line.split())]
    return [pairs(line) for line in r.stdout.splitlines()], r.stderr.strip()


def main():
    names = sorted(p.stem for p in REFERENCE.glob("*.json"))
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("model")
    p.add_argument("cases", nargs="*", metavar="CASE", help=", ".join(names))
    p.add_argument("--exe", default=str(ROOT / "bloody-qwen"))
    a = p.parse_args()
    if unknown := set(a.cases) - set(names):
        p.error(f"unknown case {', '.join(unknown)}; choose from {', '.join(names)}")
    wrong = 0
    for name in a.cases or names:
        case = json.loads((REFERENCE / f"{name}.json").read_text())
        ours, times = run(a.exe, a.model, case)
        same, gaps = 0, []
        for step, (got, want) in enumerate(zip(ours, case["top"], strict=True)):
            if got[0][0] == want[0][0]:
                same += 1
            else:
                margin = want[0][1] - want[1][1]
                wrong += margin > 0.1
                print(f"  {name}: step {step} differs; llama.cpp's first choice led by {margin:.3f}")
            got = dict(got)
            gaps += [abs(got[t] - lp) for t, lp in want[:3] if t in got and lp > LIKELY]
        print(f"{name}: {len(case['tokens'])} prompt tokens, best token equal {same}/{len(ours)}, mean gap {sum(gaps) / len(gaps):.3f} | {times}", flush=True)
    sys.exit(1 if wrong else 0)


main()
