from agentic_rag_harness.rag import _collection, record_eval
from agentic_rag_harness.model import chat

CASES = [
    ("D1", "一条 SELECT 从发给 MySQL 到返回结果，中间经过哪些环节？", ["select", "SQL"]),
    ("D2", "两个事务同时改同一行，一个读到了另一个没提交的数据，这叫什么、哪个隔离级别能防？", ["隔离"]),
    ("D3", "为什么索引用 B+ 树不用 B 树、不用哈希？", ["B+"]),
    ("D4", "给字段加了索引，查询还是全表扫描，可能是什么原因？", ["索引"]),
    ("D5", "MVCC 是怎么做到读不加锁还不读到脏数据的？", ["MVCC", "日志", "锁"]),
    ("D6", "事务隔离级别和 MVCC、锁之间是什么关系？", ["隔离", "MVCC", "锁"]),
    ("D7", "MySQL 宕机重启后数据没丢，靠的是哪几个日志？各自干什么？", ["日志"]),
    ("D8", "缓存里查一个不存在的 key，每次都打到数据库，怎么防？", ["缓存"]),
    ("O1", "进程和线程到底差在哪，为什么线程切换比进程便宜？", ["进程"]),
    ("O2", "两个进程要传一大块数据，有哪些方式，各适合什么场景？", ["通信"]),
    ("O3", "程序访问了一个不在内存里的地址，接下来系统做什么？", ["存储", "虚拟内存"]),
    ("O4", "死锁是怎么形成的，银行家算法在防什么？", ["死锁", "银行家"]),
    ("O5", "用户态和内核态为什么要分开，系统调用时发生了什么？", ["用户","核心"]),
    ("O6", "epoll 为什么比 poll 高效？", ["IO多路复用", "epoll"]),
    ("N1", "TCP 为什么要三次握手，两次不行吗？", ["握手"]),
    ("N2", "客户端主动关闭连接后，为什么还要等一阵子才能复用端口？", ["挥手", "TIME_WAIT", "内核参数"]),
    ("N3", "TCP 怎么保证数据不丢、不乱序？", ["可靠性"]),
    ("N4", "HTTPS 里对称加密和非对称加密分别用在哪，为什么要混着用？", ["HTTPS", "加密"]),
    ("N5", "浏览器第二次打开同一页面快很多，缓存是怎么判断能不能用的？", ["缓存"]),
    ("N6", "从输入 URL 到页面显示，中间发生了什么？", ["URL", "DNS"]),
    ("X1", "Kafka 的 ISR 机制是什么？", []),
    ("X2", "Go 的 GMP 调度模型讲一下", []),
    ("X3", "C++ 虚函数表是怎么实现的？", []),
]

col = _collection("bagu")
hits = 0
missed = []
for cid, q, keys in CASES:
    r = col.query(query_texts=[q], n_results=3)
    if r["distances"][0][0] > 0.40:
        msg = chat([{"role": "user", "content": f"把问题抽成3到5个专业检索关键词，空格分隔，只输出关键词：{q}"}])
        kw = msg.content.strip()
        print(cid, "kw:", kw)
        r = col.hybrid_search(
            query={"where_document": {"$contains": kw}, "n_results": 10},
            knn={"query_texts": [q], "n_results": 10},
            rank={"rrf": {}},
            n_results=3,
        )
    sources = [f"{m.get('topic', '')}·{m.get('title', '')}" for m in r["metadatas"][0]]
    found = sum(1 for k in keys if any(k in s for s in sources))
    ok = found > 0
    hits += ok
    if not ok:
        missed.append(cid)
    # print(keys, [k in sources[0] for k in keys])
    # print([hex(ord(c)) for c in keys[0]])
    # print([hex(ord(c)) for c in sources[0]])
    print(cid, "命中" if ok else "未中", f"完整率{found}/{len(keys)}", [repr(s) for s in sources], r["distances"][0])
print(f"Recall@3 {hits}/{len(CASES)} = {hits/len(CASES):.0%}")
print("已记录", record_eval("hybrid-fallback", hits, len(CASES), missed))
