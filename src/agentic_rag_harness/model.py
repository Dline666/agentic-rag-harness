import os
from openai import OpenAI
from dotenv import load_dotenv

# usage & silent mode
last_usage = None
_silent = False

load_dotenv()
client = OpenAI(
    base_url=os.environ.get("LLM_BASE_URL", "http://127.0.0.1:3425/v1"),
    api_key=os.environ.get("LLM_API_KEY", "magpie"),
    timeout=60,
    max_retries=2
)
MODEL = os.environ.get("LLM_MODEL", "auto/deepseek-v4.1-flash")

from openai.types.chat import ChatCompletionMessage, ChatCompletionMessageToolCall
from openai.types.chat.chat_completion_message_tool_call import Function

def chat(messages, tools=None):
    global last_usage
    stream = client.chat.completions.create(model=MODEL, messages=messages, tools=tools, stream=True)
    content, calls = "", {}
    for chunk in stream:
        if not chunk.choices:
            last_usage = chunk.usage
            continue
        delta = chunk.choices[0].delta
        if delta.content:
            if not _silent:
                print(delta.content, end="", flush=True)
            content += delta.content
        for tc in delta.tool_calls or []:
            c = calls.setdefault(tc.index, {"id": "", "name": "", "args": ""})
            if tc.id: c["id"] = tc.id
            if tc.function and tc.function.name: c["name"] += tc.function.name
            if tc.function and tc.function.arguments: c["args"] += tc.function.arguments
    if content and not _silent:
        print()
    tool_calls = [ChatCompletionMessageToolCall(id=c["id"], type="function",
        function=Function(name=c["name"], arguments=c["args"])) for c in calls.values()] or None
    return ChatCompletionMessage(role="assistant", content=content or None, tool_calls=tool_calls)

def set_silent(silent: bool):
    global _silent
    _silent = silent
