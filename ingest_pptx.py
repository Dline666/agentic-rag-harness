import sys
from pptx import Presentation
from agentic_rag_harness.rag import ingest

path = sys.argv[1]
prs = Presentation(path)
ids, docs, metas = [], [], []
for i, slide in enumerate(prs.slides, 1):
    text = "\n".join(s.text for s in slide.shapes if s.has_text_frame and s.text.strip())
    if len(text) < 20:
        continue
    ids.append(f"{path}-{i}")
    docs.append(text)
    metas.append({"source": f"{path} 第{i}页"})
ingest(ids, docs, metas)
print(f"入库 {len(ids)} 块")
