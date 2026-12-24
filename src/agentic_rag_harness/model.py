import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
client = OpenAI(
    base_url=os.environ.get("LLM_BASE_URL", "http://127.0.0.1:3425/v1"),
    api_key=os.environ.get("LLM_API_KEY", "magpie"),
)
MODEL = os.environ.get("LLM_MODEL", "auto/deepseek-v4.1-flash")

def chat(messages, tools=None):
    resp = client.chat.completions.create(model=MODEL, messages=messages, tools=tools)
    return resp.choices[0].message
