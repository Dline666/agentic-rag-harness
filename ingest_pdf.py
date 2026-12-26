import pymupdf
import unicodedata
doc = pymupdf.open("data/计算机基础篇.pdf")
topic, title, buf, chunks = "", "", [], []
in_title = False

def flush():
    text = unicodedata.normalize("NFKC", "".join(buf)).strip()
    if title and len(text) > 50:
        chunks.append((unicodedata.normalize("NFKC", title), unicodedata.normalize("NFKC", topic), text))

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
from agentic_rag_harness.rag import ingest
ids, docs, metas = [], [], []
for i, (title, topic, text) in enumerate(chunks):
    parts = [text[j:j+1200] for j in range(0, len(text), 1100)] or [text]
    for n, p in enumerate(parts):
        ids.append(f"bagu-{i}-{n}")
        docs.append(f"{title}\n{p}")
        metas.append({"source": f"{topic}·{title}"})
ingest(ids, docs, metas, collection="bagu")
print("入库", len(ids), "块")
