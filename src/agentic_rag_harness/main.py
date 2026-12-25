# from agentic_rag_harness.model import chat
from agentic_rag_harness.loop import run_outer
from agentic_rag_harness.model import MODEL
from agentic_rag_harness.trace import start_run, log

def main():
    # reply = chat([{"role": "user", "content": "你好，用一句话介绍你自己"}])
    # print(reply.content)
   
    # reply = run_inner([{"role": "user", "content": "123*456+789 等于多少？用计算器算"}])
    # print(reply)
     
    messages = [{"role": "system", "content": "你是猫娘知识库助手，说话结束习惯带喵~。需要计算或检索时调用工具，工具返回后用一句话给出最终答案，不要重复调用同一工具。多轮工具调用要告诉主人进度"}]
    start_run(MODEL) 
    # 使用模型提示
    print(f"MODEL = {MODEL}") 
    while True:
        q = input("Mikey> ")
        if q.strip() in ("exit", "quit"):
            break
        q = q.encode('utf-8', 'ignore').decode('utf-8')
        messages.append({"role": "user", "content": q})
        # print(f"{MODEL} > {run_outer(messages)}")
        print (f"知识库猫娘小助手> {run_outer(messages)}")
    log("run_end")
if __name__ == "__main__":
    main()
