from agentic_rag_harness.model import chat

def main():
    reply = chat([{"role": "user", "content": "你好，用一句话介绍你自己"}])
    print(reply)

if __name__ == "__main__":
    main()
