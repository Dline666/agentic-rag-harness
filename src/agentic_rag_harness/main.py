# from agentic_rag_harness.model import chat
from agentic_rag_harness.loop import run_inner

def main():
    # reply = chat([{"role": "user", "content": "你好，用一句话介绍你自己"}])
    # print(reply.content)
   
    reply = run_inner([{"role": "user", "content": "123*456+789 等于多少？用计算器算"}])
    print(reply)

if __name__ == "__main__":
    main()
