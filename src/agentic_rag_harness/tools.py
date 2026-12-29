from dataclasses import dataclass
from typing import Callable
from agentic_rag_harness.rag import search, topics
import ast, operator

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

# calculate with AST
OPS = {ast.Add: operator.add, ast.Sub: operator.sub,
       ast.Mult: operator.mul, ast.Div: operator.truediv,
       ast.Mod: operator.mod, ast.Pow: operator.pow,
       ast.USub: operator.neg, ast.UAdd: operator.pos}
def _eval(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in OPS:
        return OPS[type(node.op)](_eval(node.left), _eval(node.right))
    if isinstance(node, ast.UnaryOp) and type(node.op) in OPS:
        return OPS[type(node.op)](_eval(node.operand))
    raise ValueError(f"不允许的表达式: {ast.dump(node)}")
def _calc(expression):
    return _eval(ast.parse(expression, mode="eval").body)

# tools register
register(Tool(
    name="calculator",
    description="Evaluate a math expression, e.g. 3*7+1",
    parameters={"type": "object", "properties": {"expression": {"type": "string"}}, "required": ["expression"]},
    execute=_calc,
))

register(Tool(
    name="retrieve",
    description=f"检索知识库，返回带出处的原文片段。query 传3到5个专业关键词空格分隔，不要传完整问句。回答知识问题前先检索。可选参数 topic 限定专题，取值：{'、'.join(topics())}。不确定时不传。",
    parameters={"type": "object", "properties": {"query": {"type": "string"}, "topic": {"type": "string"}}, "required": ["query"]},
    execute=lambda query, topic=None: search(query, topic=topic),
))

register(Tool(
    name="quiz",
    description="出题工具。topic 传主题关键词，返回知识库原文片段。拿到后基于原文出一道题，只出题不给答案，等用户回答后再对照原文判分并给出处。",
    parameters={"type": "object", "properties": {"topic": {"type": "string"}}, "required": ["topic"]},
    execute=lambda topic: search(topic)[:1500],
))
