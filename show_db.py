from agentic_rag_harness.rag import _collection

for name in ["documents", "eval_results", "retrieval_logs"]:
    r = _collection(name).get(limit=100)
    rows = list(zip(r["ids"], r["documents"], r["metadatas"]))
    if name == "retrieval_logs":
        rows = rows[-5:]
    print(f"\n== {name} ({len(r['ids'])} rows) ==")
    for i, d, m in rows:
        if name == "retrieval_logs":
            print(f"{m.get('route', ''):<7} returned={m.get('returned')} top1={m.get('top1_distance', 0):.4f} topic={m.get('topic', '') or '-'}  {d}")
        else:
            print(i, "|", d, "|", m)

r = _collection("bagu").get(limit=1000)
print(f"\n== chunks/bagu ({len(r['ids'])} rows) ==")
for i, m in list(zip(r["ids"], r["metadatas"]))[:5]:
    print(i, "|", m)
print("topics:", {t: sum(1 for m in r["metadatas"] if m.get("topic") == t)
                  for t in sorted({m.get("topic", "") for m in r["metadatas"]})})
