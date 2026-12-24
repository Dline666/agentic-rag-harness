import json
from agentic_rag_harness.model import chat
from agentic_rag_harness.tools import registry, execute_tool

def run_inner(messages, max_turns=10):
    specs = [t.spec() for t in registry.values()]
    for turn in range(max_turns):
        msg = chat(messages, tools=specs)
        messages.append(msg)
        if not msg.tool_calls:
            return msg.content
        for call in msg.tool_calls:
            args = json.loads(call.function.arguments)
            result = execute_tool(call.function.name, args)
            print(f"[tool] {call.function.name}({args}) -> {result['content']}")
            messages.append({"role": "tool", "tool_call_id": call.id, "content": result["content"]})
    return "max turns reached"
