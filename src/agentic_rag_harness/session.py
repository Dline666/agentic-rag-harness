import json, os, time
from pathlib import Path

DIR = Path(__file__).resolve().parents[2] / "sessions"

def _dump(messages):
    out = []
    for m in messages:
        if isinstance(m, dict):
            if m.get("role") != "system":
                out.append(m)
        else:
            d = {"role": "assistant", "content": m.content}
            if m.tool_calls:
                d["tool_calls"] = [{"id": t.id, "type": "function",
                    "function": {"name": t.function.name, "arguments": t.function.arguments}}
                    for t in m.tool_calls]
            out.append(d)
    return out

def append(path, messages):
    with open(path, "a", encoding="utf-8") as f:
        for m in _dump(messages):
            f.write(json.dumps(m, ensure_ascii=False) + "\n")

def load(path):
    lines = path.read_text(encoding="utf-8").splitlines()
    header = json.loads(lines[0])
    return header, [json.loads(x) for x in lines[1:] if x.strip()]

def load_latest():
    files = sorted(DIR.glob("*.jsonl")) if DIR.exists() else []
    if not files:
        return None, []
    try:
        return files[-1], load(files[-1])[1]
    except Exception:
        return None, []
