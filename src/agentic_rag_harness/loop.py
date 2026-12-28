import json
import time
from agentic_rag_harness.model import chat
from agentic_rag_harness.tools import registry, execute_tool
from agentic_rag_harness.hooks import run_hooks
from agentic_rag_harness.trace import log
from . import model

# msg queue
steering_queue = []
followup_queue = []
_silent = False

# out loop 
def run_outer(messages):
    while True:
        reply = run_inner(messages)
        if not followup_queue:
            return reply
        messages.append({"role": "user", "content": followup_queue.pop(0)})

# inner loop 
def run_inner(messages, max_turns=10):
    specs = [t.spec() for t in registry.values()]
    for turn in range(max_turns):
        # tools begin
        t0 = time.time()
        msg = chat(messages, tools=specs)
        u = model.last_usage
        log("model_call", ms=int((time.time()-t0)*1000), prompt=u.prompt_tokens if u else None, completion=u.completion_tokens if u else None)
        if u and not _silent:
            print(f"\n[本轮 输入 {u.prompt_tokens:,} · 输出 {u.completion_tokens:,} · 合计 {u.prompt_tokens+u.completion_tokens:,} tokens]")

        messages.append(msg)
        if not msg.tool_calls:
            return msg.content
        for call in msg.tool_calls:
            args = json.loads(call.function.arguments)
            # hook检查
            checked = run_hooks(call.function.name, args)
            if "error" in checked:
                result = {"isError": True, "content": checked["error"]}
            else:
                result = execute_tool(call.function.name, checked["args"])  

            if not _silent:
                print(f"[tool] {call.function.name}({args}) -> {result['content']}")
            # trace log
            log("tool_call", name=call.function.name, args=args, result=result["content"], blocked="error" in checked)
            messages.append({"role": "tool", "tool_call_id": call.id, "content": result["content"]})
        while steering_queue:
            messages.append({"role": "user", "content": steering_queue.pop(0)})
    return "max turns reached"

def set_silent(silent: bool):
    global _silent
    _silent = silent
