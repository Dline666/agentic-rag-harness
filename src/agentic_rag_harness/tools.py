from dataclasses import dataclass
from typing import Callable

@dataclass
class Tool:
    name: str
    description: str
    parameters: dict
    execute: Callable

    def spec(self):
        return {"type": "function", "function": {"name": self.name, "description": self.description, "parameters": self.parameters}}

registry = {}

def register(tool):
    registry[tool.name] = tool

def execute_tool(name, args):
    tool = registry.get(name)
    if tool is None:
        return {"isError": True, "content": f"unknown tool {name}, available: {list(registry)}"}
    for field in tool.parameters.get("required", []):
        if field not in args:
            return {"isError": True, "content": f"missing required field {field}, please retry with it"}
    try:
        return {"isError": False, "content": str(tool.execute(**args))}
    except Exception as e:
        return {"isError": True, "content": f"tool {name} failed: {e}"}

def _calc(expression):
    return eval(expression, {"__builtins__": {}}, {})

register(Tool(
    name="calculator",
    description="Evaluate a math expression, e.g. 3*7+1",
    parameters={"type": "object", "properties": {"expression": {"type": "string"}}, "required": ["expression"]},
    execute=_calc,
))

from agentic_rag_harness.rag import search

register(Tool(
    name="retrieve",
    description="检索知识库，返回带出处的原文片段。query 传3到5个专业关键词空格分隔，不要传完整问句。回答知识问题前先检索。",
    parameters={"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]},
    execute=lambda query: search(query),
))
