#!/usr/bin/env python3
"""Export ccode session jsonl files to handed-over session JSON (messages oldest first)."""
import json, glob, os, sys

OUT = "/root/makefun/news-entry/sessions_handover"
os.makedirs(OUT, exist_ok=True)
files = sorted(glob.glob("/root/.ccode/projects/-root-makefun-news-entry/*.jsonl"))
count = 0
for fp in files:
    meta = None
    msgs = []
    for line in open(fp):
        try:
            d = json.loads(line)
        except Exception:
            continue
        t = d.get("type")
        ts = d.get("ts") or d.get("startedAt")
        if t == "meta":
            meta = d
        elif t == "user":
            msgs.append({"role": "user", "content": d.get("text", ""), "timestamp": ts})
        elif t == "assistant":
            m = {"role": "assistant", "content": d.get("text", ""), "timestamp": ts}
            model = d.get("model") or (meta or {}).get("model")
            if model:
                m["model"] = model
            msgs.append(m)
        elif t == "tool_result":
            msgs.append({"role": "tool", "content": str(d.get("text", ""))[:2000], "timestamp": ts})
    if not msgs:
        continue
    name = os.path.basename(fp).replace(".jsonl", ".json")
    out = {
        "harness": "ccode",
        "model": (meta or {}).get("model", "ccode-pro/glm-5.3"),
        "handed_over": "ccode CLI keeps no per-message timestamps in its session log; exported verbatim by hand",
        "messages": msgs,
    }
    json.dump(out, open(os.path.join(OUT, name), "w"), indent=1)
    count += 1
print("exported", count, "sessions to", OUT)
