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

def save(path, messages):
    DIR.mkdir(exist_ok=True)
    tmp = str(path) + ".tmp"
    Path(tmp).write_text(json.dumps(_dump(messages), ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, path)

def load_latest():
    files = sorted(DIR.glob("*.json")) if DIR.exists() else []
    if not files:
        return None, []
    try:
        return files[-1], json.loads(files[-1].read_text(encoding="utf-8"))
    except Exception:
        return None, []
