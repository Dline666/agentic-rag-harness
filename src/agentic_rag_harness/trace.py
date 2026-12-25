import json, time, os
from datetime import datetime

_path = None

def start_run(model):
    global _path
    os.makedirs("traces", exist_ok=True)
    _path = f"traces/{datetime.now():%Y%m%d-%H%M%S}.jsonl"
    log("run_start", model=model)

def log(event, **fields):
    if _path is None:
        return
    row = {"ts": datetime.now().isoformat(), "event": event, **fields}
    try:
        with open(_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    except Exception as e:
        print(f"[trace warn] {e}")
