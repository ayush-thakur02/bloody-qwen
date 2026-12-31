#!/usr/bin/env python3
"""Records reference output for compare.py from a running llama.cpp server.

    llama-server -m MODEL.gguf -c 4096 -np 1 --port 8080
    scripts/verify/record.py NAME "The quick brown fox" -n 24
    scripts/verify/record.py NAME --chat "What is 17*23?" --think low -n 48
"""
import argparse, json, pathlib, urllib.request

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("name")
p.add_argument("text")
p.add_argument("-n", type=int, default=24, help="tokens to generate")
p.add_argument("--chat", action="store_true", help="wrap the text in the chat format")
p.add_argument("--think", default="off", choices=["off", "low", "high", "xhigh"])
p.add_argument("--server", default="http://127.0.0.1:8080")
a = p.parse_args()


def post(path, body):
    r = urllib.request.Request(a.server + path, json.dumps(body).encode(), {"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(r))


text = a.text
if a.chat:
    text = (f"<|im_start|>system\nReasoning effort is set to {a.think}.<|im_end|>\n<|im_start|>user\n{text}<|im_end|>\n"
            f"<|im_start|>assistant\n<think>" + ("</think>" if a.think == "off" else ""))
tokens = post("/tokenize", {"content": text, "parse_special": True})["tokens"]
r = post("/completion", {"prompt": tokens, "n_predict": a.n, "temperature": 0, "top_k": 1, "n_probs": 10, "cache_prompt": False, "return_tokens": True})
top = [[[q["id"], q["logprob"]] for q in s["top_logprobs"]] for s in r["completion_probabilities"]]
out = pathlib.Path(__file__).resolve().parents[2] / f"testdata/reference/{a.name}.json"
out.write_text(json.dumps({"tokens": tokens, "out": r["tokens"], "top": top}, separators=(",", ":")))
print(f"{out}: {len(tokens)} prompt tokens, {len(top)} steps: {r['content']!r}")
