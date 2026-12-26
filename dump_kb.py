import sys
from agentic_rag_harness.rag import _collection
name = sys.argv[1] if len(sys.argv) > 1 else "bagu"
r = _collection(name).get()
for i, doc, meta in zip(r["ids"], r["documents"], r["metadatas"]):
    print(f"=== {meta.get('source')} ===")
    print(doc[:200].replace("\n", " "))
print(f"共 {len(r['ids'])} 块")
