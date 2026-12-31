#!/usr/bin/env python3
"""Measures prompt and generation speed, alternating between programs.

Speeds on a shared computer drift by tens of percent within minutes, so only numbers from
alternating runs can be compared. Give several builds of bloody-qwen, a llama.cpp server, or both.

    scripts/verify/benchmark.py MODEL.gguf
    scripts/verify/benchmark.py MODEL.gguf --exe ./bloody-qwen --exe ./older-build
    scripts/verify/benchmark.py MODEL.gguf --llama path/to/llama-server
"""
import argparse, json, pathlib, re, statistics, subprocess, time, urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[2]
PORT = 8097

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("model")
p.add_argument("--exe", action="append", help="a build of bloody-qwen; may be repeated")
p.add_argument("--llama", help="llama-server to compare with")
p.add_argument("--prompt", type=int, default=512, help="prompt tokens, at most 2588 (default 512)")
p.add_argument("-n", type=int, default=24, help="tokens to generate (default 24)")
p.add_argument("--rounds", type=int, default=3)
p.add_argument("--threads", type=int, default=4, help="threads for llama.cpp (default 4)")
a = p.parse_args()
tokens = json.loads((ROOT / "testdata/reference/long.json").read_text())["tokens"][:a.prompt]


def ours(exe):
    r = subprocess.run([exe, "eval", "--model", a.model, "--tokens", ",".join(map(str, tokens)), "-n", str(a.n + 1)], capture_output=True, text=True, check=True)
    prompt, decode = map(int, re.findall(r"(\d+) ms", r.stderr))
    return len(tokens) * 1e3 / prompt, a.n * 1e3 / decode


def llama(_):
    body = {"prompt": tokens, "n_predict": a.n + 1, "temperature": 0, "top_k": 1, "cache_prompt": False, "ignore_eos": True}
    r = urllib.request.Request(f"http://127.0.0.1:{PORT}/completion", json.dumps(body).encode(), {"Content-Type": "application/json"})
    t = json.load(urllib.request.urlopen(r))["timings"]
    return t["prompt_per_second"], t["predicted_per_second"]


runs = [(e, ours) for e in a.exe or [str(ROOT / "bloody-qwen")]]
server = None
if a.llama:
    runs.append(("llama.cpp", llama))
    server = subprocess.Popen([a.llama, "-m", a.model, "-t", str(a.threads), "-c", "4096", "-np", "1", "-b", "2048", "-ub", "512", "--port", str(PORT)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
try:
    while server:
        try:
            urllib.request.urlopen(f"http://127.0.0.1:{PORT}/health")
            break
        except OSError:
            if server.poll() is not None:
                raise SystemExit("llama-server stopped before it was ready")
            time.sleep(1)
    seen = {name: [] for name, _ in runs}
    for i in range(a.rounds):
        for name, f in runs:
            seen[name].append(f(name))
            print(f"round {i + 1}  {name}: prompt {seen[name][-1][0]:.1f}, generation {seen[name][-1][1]:.2f} tokens/s", flush=True)
finally:
    if server:
        server.terminate()
        server.wait()
print()
for name, v in seen.items():
    print(f"{name}: median prompt {statistics.median(x[0] for x in v):.1f}, generation {statistics.median(x[1] for x in v):.2f} tokens/s")
