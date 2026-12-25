from pyseekdb import Client

_client = Client(path="./kb.db")
_col = _client.get_or_create_collection("kb")

def ingest(ids, docs, metas=None):
    _col.upsert(ids=ids, documents=docs, metadatas=metas or [{}]*len(ids))
    _col.refresh_index()

def search(query, k=3):
    r = _col.query(query_texts=[query], n_results=k)
    out = []
    for doc, meta in zip(r["documents"][0], r["metadatas"][0]):
        src = meta.get("source", "未知出处")
        out.append(f"[{src}] {doc}")
    return "\n".join(out) or "知识库无相关内容"
