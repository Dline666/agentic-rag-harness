from pyseekdb import Client
# from sentence_transformers import SentenceTransformer
import threading, itertools, time, sys

_client = Client(path="./kb.db")

def _spin(stop):
    for c in itertools.cycle("⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏"):
        if stop.is_set(): break
        sys.stdout.write(f"\r加载 embedding 模型 {c}"); sys.stdout.flush(); time.sleep(0.1)
    sys.stdout.write("\r模型就绪          \n")


#_model = SentenceTransformer("BAAI/bge-small-zh-v1.5")
_model = None
def _get_model():
    global _model
    if _model is None:
        from sentence_transformers import SentenceTransformer
        stop = threading.Event()
        t = threading.Thread(target=_spin, args=(stop,), daemon=True); t.start()
        _model = SentenceTransformer("BAAI/bge-small-zh-v1.5") 
        stop.set(); t.join()
    return _model
#def _embed(texts):
#    return _model.encode(texts, normalize_embeddings=True).tolist()
#_col = _client.get_or_create_collection("kb2", embedding_function=_embed)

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

def search(query, k=3, collection="bagu", max_dist=0.45):
    col = _collection(collection)
    r = col.query(query_texts=[query], n_results=k)
    if r["distances"][0] and r["distances"][0][0] > 0.40:
        r = col.hybrid_search(
            query={"where_document": {"$contains": query}, "n_results": 10},
            knn={"query_texts": [query], "n_results": 10},
            rank={"rrf": {}},
            n_results=k,
        )
        lines = [f"[{m.get('source','未知出处')}] {d}" for d, m in zip(r["documents"][0], r["metadatas"][0])]
        seen = set()
        uniq = []
        for line in lines:
            src = line.split("]")[0]
            if src not in seen:
                seen.add(src)
                uniq.append(line)
        return "\n\n".join(uniq) or "知识库无相关内容"
    out = []
    for doc, meta, dist in zip(r["documents"][0], r["metadatas"][0], r["distances"][0]):
        if dist > max_dist:
            continue
        out.append(f"[{meta.get('source', '未知出处')}] {doc}")
    return "\n".join(out) or "知识库无相关内容"
