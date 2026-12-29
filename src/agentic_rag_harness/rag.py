from pyseekdb import Client
import threading, itertools, time, sys

_client = Client(path="./kb.db")
_silent = False

def _spin(stop):
    for c in itertools.cycle("⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏"):
        if stop.is_set(): break
        sys.stdout.write(f"\r加载 embedding 模型 {c}"); sys.stdout.flush(); time.sleep(0.1)
    sys.stdout.write("\r模型就绪          \n")

_model = None
_loading_callback = None

def _get_model():
    global _model
    if _model is None:
        from sentence_transformers import SentenceTransformer
        if _loading_callback:
            _loading_callback("正在加载 embedding 模型...")
        if not _silent:
            stop = threading.Event()
            t = threading.Thread(target=_spin, args=(stop,), daemon=True)
            t.start()
        _model = SentenceTransformer("BAAI/bge-small-zh-v1.5") 
        if not _silent:
            stop.set()
            t.join()
        if _loading_callback:
            _loading_callback("模型加载完成")
    return _model

class _Embed:
    dimension = 512
    def __call__(self, texts):
        if isinstance(texts, str):
            texts = [texts]
        return _get_model().encode(texts, normalize_embeddings=True).tolist()

_embed = _Embed()
_col = _client.get_or_create_collection("kb2", embedding_function=_embed)

def _collection(name):
    return _client.get_or_create_collection(name, embedding_function=_embed)

def ingest(ids, docs, metas=None, collection="kb2"):
    _col = _collection(collection)
    _col.upsert(ids=ids, documents=docs, metadatas=metas or [{}]*len(ids))
    _col.refresh_index()

def register_document(doc_id, name, kind, chunk_count):
    import time
    col = _collection("documents")
    col.upsert(
        ids=[doc_id],
        documents=[name],
        metadatas=[{"kind": kind, "chunk_count": chunk_count, "imported_at": int(time.time())}],
    )
    col.refresh_index()

def topics(collection="bagu"):
    r = _collection(collection).get(limit=1000)
    return sorted({m.get("topic", "") for m in r["metadatas"] if m.get("topic")})

def record_eval(strategy, hits, total, missed):
    import time
    col = _collection("eval_results")
    run_id = f"run-{int(time.time())}"
    col.upsert(
        ids=[run_id],
        documents=[strategy],
        metadatas=[{"hits": hits, "total": total, "recall": hits / total, "missed": ",".join(missed)}],
    )
    col.refresh_index()
    return run_id

def _log_retrieval(query, route, top1, topic, returned):
    import time
    try:
        col = _collection("retrieval_logs")
        col.upsert(
            ids=[f"log-{int(time.time()*1000)}"],
            documents=[query],
            metadatas=[{"route": route, "top1_distance": top1, "topic": topic or "", "returned": returned}],
        )
        col.refresh_index()
    except Exception:
        pass

def search(query, k=3, collection="bagu", max_dist=0.45, topic=None):
    col = _collection(collection)
    where = {"topic": topic} if topic else None
    r = col.query(query_texts=[query], n_results=k, where=where)
    if r["distances"][0] and r["distances"][0][0] > 0.40:
        r = col.hybrid_search(
            query={"where_document": {"$contains": query}, "where": where, "n_results": 10},
            knn={"query_texts": [query], "where": where, "n_results": 10},
            rank={"rrf": {}},
            n_results=k,
        )
        lines = [(m.get('title', '未知出处'), f"[{m.get('topic', '')}·{m.get('title', '未知出处')}] {d}") for d, m in zip(r["documents"][0], r["metadatas"][0])]
        seen = set()
        uniq = []
        for title, line in lines:
            if title not in seen:
                seen.add(title)
                uniq.append(line)
        _log_retrieval(query, "hybrid", r["distances"][0][0] if r["distances"][0] else -1, topic, len(uniq))
        return "\n\n".join(uniq) or "知识库无相关内容"
    out = []
    for doc, meta, dist in zip(r["documents"][0], r["metadatas"][0], r["distances"][0]):
        if dist > max_dist:
            continue
        out.append(f"[{meta.get('topic', '')}·{meta.get('title', '未知出处')}] {doc}")
    _log_retrieval(query, "vector", r["distances"][0][0] if r["distances"][0] else -1, topic, len(out))
    return "\n".join(out) or "知识库无相关内容"

def set_silent(silent: bool):
    global _silent
    _silent = silent

def set_loading_callback(callback):
    global _loading_callback
    _loading_callback = callback


