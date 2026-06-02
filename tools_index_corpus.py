"""Bulk-index the converted corpus into the FAISS store (one-time setup).

In : sandbox/corpus/*.md
Out: state/memory.json + state/index.faiss + state/index_ids.json
Run: uv run python tools_index_corpus.py

Embeddings are produced by Ollama's batched /api/embed with the SAME
`search_document:` prefix the gateway applies for nomic-embed-text — verified
cosine-identical (1.00000) to gateway.embed(), so query-time vectors (which the
agent gets from the gateway with the `search_query:` prefix) align exactly. We
batch + go direct only for this one-time bulk load; the agent still embeds via
the gateway at runtime.

Design choices:
  - Cap each doc to MAX_CHUNKS so a 2000-page manual can't swamp the index;
    every doc still contributes (>=50-own-items bar holds) and the index stays fast.
  - Embed the FULL CHUNK TEXT (not the 120-char descriptor add_fact embeds) so
    semantic retrieval keys off chunk content. Stored value shape matches what
    search_knowledge renders (value.chunk / chunk_index / source).
  - Save memory.json + FAISS once (the provided add_fact rewrites per item, O(n^2)).
"""
import httpx

import memory as memmod
from mcp_server import _chunk_text
from schemas import MemoryItem, new_id
from pathlib import Path

CORPUS = Path(__file__).parent / "sandbox" / "corpus"
MAX_CHUNKS = 50
BATCH = 32
OLLAMA = "http://localhost:11434/api/embed"
MODEL = "nomic-embed-text"

MAX_CHARS = 2000  # nomic context ~2048 tokens; dense datasheet chunks tokenize big, so clip embed input (stored chunk stays full)

def embed_batch(texts: list[str]) -> list[list[float]]:
    inputs = ["search_document: " + (t[:MAX_CHARS] if t.strip() else "empty") for t in texts]
    r = httpx.post(OLLAMA, json={"model": MODEL, "input": inputs}, timeout=300)
    r.raise_for_status()
    return r.json()["embeddings"]

def main() -> None:
    memmod.clear()
    mds = sorted(CORPUS.glob("*.md"))
    metas: list[tuple[str, dict, str]] = []  # (descriptor, value, chunk_text)
    for md in mds:
        text = md.read_text(encoding="utf-8")
        chunks = _chunk_text(text)[:MAX_CHUNKS]
        source = f"sandbox:corpus/{md.name}"
        for i, chunk in enumerate(chunks):
            preview = chunk[:120].replace("\n", " ")
            descriptor = f"[{source} chunk {i+1}/{len(chunks)}] {preview}"
            value = {"chunk": chunk, "chunk_index": i, "total_chunks": len(chunks), "source": source}
            metas.append((descriptor, value, chunk))
        print(f"  chunked {len(chunks):>3}  {md.name}", flush=True)

    print(f"\nEmbedding {len(metas)} chunks in batches of {BATCH} ...", flush=True)
    items: list[MemoryItem] = []
    vi = memmod.VectorIndex(memmod.STATE_PATH.parent)
    for start in range(0, len(metas), BATCH):
        batch = metas[start:start + BATCH]
        embs = embed_batch([m[2] for m in batch])
        for (descriptor, value, _chunk), emb in zip(batch, embs):
            item = MemoryItem(
                id=new_id("mem"), kind="fact",
                keywords=list(memmod._tokens(descriptor))[:10],
                descriptor=descriptor, value=value, embedding=emb,
                source=value["source"], run_id="corpus-index",
            )
            items.append(item)
            vi.add(item.id, emb)
        print(f"  embedded {min(start+BATCH, len(metas)):>4}/{len(metas)}", flush=True)

    memmod._save(items)
    vi.persist()
    print(f"\nDONE: {len(items)} chunks from {len(mds)} docs | faiss size: {vi.size}")

if __name__ == "__main__":
    main()
