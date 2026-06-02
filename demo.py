"""One-command demo for the Session-7 RAG submission video.

Run (and screen-record):  uv run python demo.py

Walks through, with titled banners, the terminal-showable proof:
  0. Environment is live (gateway + Ollama)
  1. Architecture gate: Perception SYSTEM has zero MCP tool names
  2. The two new tools live in Decision via docstrings
  3. Corpus overview (56 items)
  4. Base queries E-H  (E index->extract; F persistence across a killed process;
     G semantic recall with grep proof; H cross-doc)
  5. Five custom queries WITH the index (grounded)
  6. Semantic-recall grep proof (query words absent from answering chunks)
  7. Five custom queries WITHOUT the index (NO_RETRIEVAL) -> generic/hallucinated

State is managed automatically: the current corpus index is snapshotted, base
queries run on a clean papers index, then the corpus index is restored. Nothing
is left changed when the demo finishes.

Portable: all checks are Python (no grep/curl needed in your shell).
"""
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import httpx

ROOT = Path(__file__).parent
PY = sys.executable
STATE = ROOT / "state"
SNAP = ROOT / "_demo_corpus_snapshot"
TOOL_NAMES = ["web_search", "fetch_url", "get_time", "currency_convert", "read_file",
              "list_dir", "create_file", "update_file", "edit_file", "index_document", "search_knowledge"]

def banner(title: str) -> None:
    print("\n\n" + "=" * 80)
    print(f"   {title}")
    print("=" * 80, flush=True)

def child_env(**extra) -> dict:
    e = dict(os.environ); e["PYTHONUTF8"] = "1"; e.update(extra)
    return e

FLAG = ROOT / ".no_retrieval"

def set_no_retrieval(on: bool) -> None:
    if on:
        FLAG.write_text("1")          # mcp_server checks this sentinel per tool call
    else:
        FLAG.unlink(missing_ok=True)

def agent(query: str, max_iters: int | None = None) -> None:
    env = child_env(MAX_ITERATIONS=str(max_iters)) if max_iters else child_env()
    subprocess.run([PY, str(ROOT / "agent7.py"), query], env=env, cwd=str(ROOT))

def clear_state() -> None:
    subprocess.run([PY, "-c", "import memory; memory.clear()"], env=child_env(), cwd=str(ROOT))

def snapshot_corpus() -> None:
    if SNAP.exists(): shutil.rmtree(SNAP)
    if STATE.exists(): shutil.copytree(STATE, SNAP)

def restore_corpus() -> None:
    if STATE.exists(): shutil.rmtree(STATE)
    if SNAP.exists(): shutil.copytree(SNAP, STATE)

def grep_file(path: Path, terms: list[str]) -> list[str]:
    text = path.read_text(encoding="utf-8", errors="replace")
    return [t for t in terms if re.search(rf"\b{re.escape(t)}\b", text)]


def main() -> None:
    snapshot_corpus()  # current state/ holds the corpus index; preserve it
    try:
        # 0 -----------------------------------------------------------------
        banner("0.  ENVIRONMENT IS LIVE  (gateway V7 :8107 + Ollama nomic)")
        try:
            r = httpx.get("http://localhost:8107/v1/embedders", timeout=5).json()
            print(f"  gateway /v1/embedders -> order={r['order']} model={r['models']} dim={r['fixed_dim']}")
        except Exception as e:
            print(f"  !! gateway not up: {e}  (start it: uv run --directory llm_gatewayV7 python main.py)")

        # 1 -----------------------------------------------------------------
        banner("1.  ARCHITECTURE GATE  (Perception SYSTEM must contain ZERO MCP tool names)")
        # check the SYSTEM prompt only, not comments
        import perception as _p
        sys_prompt = "".join(str(v) for k, v in vars(_p).items() if "SYSTEM" in k.upper() and isinstance(v, str))
        hits = [t for t in TOOL_NAMES if t in sys_prompt]
        print(f"  tool names found inside Perception's SYSTEM prompt: {hits if hits else 'NONE'}")
        print("  PASS - Perception decomposes goals; Decision owns tools." if not hits else "  FAIL")

        # 2 -----------------------------------------------------------------
        banner("2.  NEW TOOLS LIVE IN DECISION VIA DOCSTRINGS (never named in Perception)")
        import mcp_server as _m
        for name in ("index_document", "search_knowledge", "knowledge_stats"):
            doc = (getattr(_m, name).__doc__ or "").strip().split("\n")[0]
            print(f"  {name}: {doc}")

        # 3 -----------------------------------------------------------------
        banner("3.  CORPUS OVERVIEW  (your documents, path b: desktop document-RAG)")
        pdfs = list((ROOT / "sandbox" / "corpus").glob("*.pdf"))
        papers = list((ROOT / "sandbox" / "papers").glob("*.md"))
        print(f"  own corpus PDFs: {len(pdfs)}   provided papers: {len(papers)}   total: {len(pdfs)+len(papers)} items")
        print(f"  manifest: CORPUS_MANIFEST.md   |   custom queries: CUSTOM_QUERIES.md")

        # 4 -----------------------------------------------------------------
        banner("4.  BASE QUERIES E-H  (the RAG core) - running on a CLEAN papers index")
        clear_state()
        banner("E  -  single-doc index -> extract")
        agent("Index the file papers/attention.md and tell me what the three key contributions of the Transformer architecture are according to this paper.")
        banner("F (Run 1)  -  index every paper and persist to disk")
        agent("Index every .md file under papers/. Confirm how many chunks were indexed in total.")
        ids = json.loads((STATE / "index_ids.json").read_text()) if (STATE / "index_ids.json").exists() else []
        print(f"\n  >> persisted FAISS index on disk: {len(ids)} vectors in state/index.faiss"
              f" (15 paper chunks + the run's query/tool-outcome memory) -- survives the process exit")
        banner("F (Run 2)  -  FRESH PROCESS (previous one exited) answers from the persisted index, NO re-index")
        agent("Across the papers I have indexed, what do they say about chain-of-thought reasoning?")
        banner("G  -  SEMANTIC RECALL.  First prove the phrase is in NO chunk:")
        g_hits = [p.name for p in papers if re.search(r"credit assignment", p.read_text(encoding="utf-8", errors="replace"), re.I)]
        print(f"  grep 'credit assignment' across papers/ -> {len(g_hits)} hits  (0 = only dense retrieval can find it)")
        agent("Across these papers, how do they handle the credit assignment problem?")
        banner("H  -  cross-document synthesis")
        agent("Compare how the ReAct paper and the Chain-of-Thought paper differ in their treatment of intermediate reasoning.")

        # restore corpus index for the custom queries
        restore_corpus()

        customs = [
            "How does the DRV8323 keep both MOSFETs in a half-bridge from conducting at the same time, and how is that configured?",
            "Across my corpus, how do these designs keep the motor from losing sync at low speed?",
            "How is integrator anti-windup handled in the current and speed control loops?",
            "Compare how the DRV8323 and the TMC6200 approach phase-current sensing.",
            "What gate-drive configuration and current-sensing approach does the TMC6200 recommend for a 3-phase BLDC motor?",
        ]

        # 5 -----------------------------------------------------------------
        banner("5.  FIVE CUSTOM QUERIES  -  WITH the corpus index (grounded answers)")
        for i, q in enumerate(customs, 1):
            banner(f"Custom Q{i} (WITH index):  {q}")
            agent(q)

        # 6 -----------------------------------------------------------------
        banner("6.  SEMANTIC-RECALL PROOF  -  query words absent from the answering chunks")
        import memory as _mem
        for label, q, term in [("Q2", customs[1], r"losing\s+sync|loses?\s+sync"),
                               ("Q3", customs[2], r"anti.?windup")]:
            hits = _mem.read(q, kinds=["fact"], top_k=5)
            n = sum(1 for h in hits if re.search(term, h.value.get("chunk", ""), re.I))
            print(f"  {label}: occurrences of /{term}/ in the 5 answering chunks = {n}   -> SEMANTIC RECALL" if n == 0 else f"  {label}: {n} (not clean)")

        # 7 -----------------------------------------------------------------
        banner("7.  FIVE CUSTOM QUERIES  -  WITHOUT the index (search_knowledge + web tools shut off)")
        print("  Same questions, empty index + no web -> agent can't ground (capped at 4 iters,")
        print("  since retrieval is off the failure is clear by iter 2-3 -- no need to burn 20).")
        set_no_retrieval(True)
        try:
            for i, q in enumerate(customs, 1):
                clear_state()
                banner(f"Custom Q{i} (WITHOUT index):  {q}")
                agent(q, max_iters=4)
        finally:
            set_no_retrieval(False)

        banner("DONE.  8 base + 5 custom = 13 traces  |  56-item corpus  |  FAISS  |  one embedding model (nomic 768-d)")
    finally:
        set_no_retrieval(False)
        restore_corpus()
        if SNAP.exists(): shutil.rmtree(SNAP)
        print("\n[demo] corpus index restored; state/ unchanged from before the demo.")

if __name__ == "__main__":
    main()
