from agentic_rag_harness.rag import _col
r = _col.get()
for i, doc, meta in zip(r["ids"], r["documents"], r["metadatas"]):
    print(f"=== {meta.get('source')} ===")
    print(doc[:200].replace("\n", " "))
print(f"共 {len(r['ids'])} 块")
