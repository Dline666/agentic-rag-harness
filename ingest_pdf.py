import pymupdf
import unicodedata
from agentic_rag_harness.rag import ingest, register_document
doc = pymupdf.open("data/计算机基础篇.pdf")
topic, title, buf, chunks = "", "", [], []
in_title = False

def flush():
    text = unicodedata.normalize("NFKC", "".join(buf)).strip()
    if title and len(text) > 50:
        chunks.append((unicodedata.normalize("NFKC", title), unicodedata.normalize("NFKC", topic).strip(" -·&*#"), text))

for page in doc:
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            for s in l["spans"]:
                size = round(s["size"], 1)
                t = s["text"].strip()
                if not t:
                    continue
                if size >= 23:
                    topic = t
                elif 15 <= size < 18:
                    if not in_title:
                        flush()
                        title, buf = t, []
                        in_title = True
                    else:
                        title += t
                elif size < 13:
                    in_title = False
                    buf.append(t)
flush()
print("chunk 数", len(chunks))
ids, docs, metas = [], [], []
for i, (title, topic, text) in enumerate(chunks):
    parts = [text[j:j+1200] for j in range(0, len(text), 1100)] or [text]
    for n, p in enumerate(parts):
        ids.append(f"bagu-{i}-{n}")
        docs.append(f"{title}\n{p}")
        metas.append({
            "doc_id": "bagu-pdf",
            "topic": topic,
            "title": title,
            "chunk_index": n,
            "embedding_model": "bge-small-zh-v1.5",
        })
ingest(ids, docs, metas, collection="bagu")
print("入库", len(ids), "块")

register_document("bagu-pdf", "计算机基础篇.pdf", "pdf", len(ids))
