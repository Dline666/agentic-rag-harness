# from agentic_rag_harness.model import chat
from agentic_rag_harness.loop import run_outer
from agentic_rag_harness.model import MODEL
from agentic_rag_harness.trace import start_run, log
from agentic_rag_harness.session import append, load, load_latest,DIR
import time
import json

def show_history(history):
    names = {"user": "Mikey", "assistant": "喵喵喵", "tool": "tool"}
    for m in history:
        if m.get("content"):
            print(names.get(m["role"], m["role"]), ">", m["content"])
        for t in m.get("tool_calls") or []:
            print("[tool]", t["function"]["name"], t["function"]["arguments"])

def main():
    # reply = chat([{"role": "user", "content": "你好，用一句话介绍你自己"}])
    # print(reply.content)
   
    # reply = run_inner([{"role": "user", "content": "123*456+789 等于多少？用计算器算"}])
    # print(reply)
     
    messages = [{"role": "system", "content": "你是猫娘知识库助手，说话结束习惯带喵~。回答知识问题必须先调用 retrieve 检索，检索时改写成带专业关键词的短查询，结果不相关就换关键词再检索。基于检索结果回答并标注出处；检索无相关内容时明说知识库里没有，以下是库外知识。需要计算时调用 calculator。多轮工具调用要告诉主人进度"}]
    path, history = load_latest()
    if path is None:
        path = DIR / f"{int(time.time())}.jsonl"
    messages += history
    print(f"已恢复 {len(history)} 条历史")
    show_history(history)
    start_run(MODEL) 
    # 使用模型提示
    print(f"MODEL = {MODEL}") 
    while True:
        print("Mikey> ")
        q = input()
        if q.strip() in ("exit", "quit"):
            break
        # 斜杆操作
        if q.strip() == "/new":
            messages = messages[:1]
            path = DIR / f"{int(time.time())}.jsonl"
            print("新会话")
            continue
        if q.strip() == "/resume":
            files = sorted(DIR.glob("*.jsonl"))
            for i, f in enumerate(files):
                print(i, load(f)[0].get("title", f.name))
            n = int(input("选编号: "))
            path = files[n]
            messages = messages[:1] + load(path)[1]
            print("已切换")
            show_history(messages[1:])
            continue

        q = q.encode('utf-8', 'ignore').decode('utf-8')
        before = len(messages)
        messages.append({"role": "user", "content": q})
        # print(f"{MODEL} > {run_outer(messages)}")
        # print (f"喵喵喵> {run_outer(messages)}")
        print ("喵喵喵> ")
        try:
            run_outer(messages)
            if not path.exists():
                DIR.mkdir(exist_ok=True)
                path.write_text(json.dumps({"title": q[:20]}, ensure_ascii=False) + "\n", encoding="utf-8")
            append(path, messages[before:])
        except Exception as e:
            messages.pop()
            print(f"[连接超时] {str(e)[:200]}")
    log("run_end")
if __name__ == "__main__":
    main()
