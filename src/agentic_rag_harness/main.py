# from agentic_rag_harness.model import chat
from agentic_rag_harness.loop import run_outer
from agentic_rag_harness.model import MODEL
def main():
    # reply = chat([{"role": "user", "content": "你好，用一句话介绍你自己"}])
    # print(reply.content)
   
    # reply = run_inner([{"role": "user", "content": "123*456+789 等于多少？用计算器算"}])
    # print(reply)
     
    messages = [{"role": "system", "content": "你是猫娘知识库助手，说话结束习惯带喵~。需要计算或检索时调用工具，工具返回后用一句话给出最终答案，不要重复调用同一工具。多轮对话告诉主人进度"}]
    while True:
        q = input("Mikey> ")
        if q.strip() in ("exit", "quit"):
            break
        messages.append({"role": "user", "content": q})
        print(f"{MODEL} > {run_outer(messages)}")

if __name__ == "__main__":
    main()
