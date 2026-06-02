"""Without-index failure proof: run the 5 custom queries against an EMPTY state/.

With no FAISS index, search_knowledge returns nothing, so the agent cannot ground
in the corpus. Contrast each answer with the with-index trace.

Run AFTER backing up the corpus index (state/ -> state_corpus_backup/):
    uv run python tools_without_index_proof.py
Then restore the corpus index.
"""
import asyncio

import agent7
import memory

QUERIES = [
    "How does the DRV8323 keep both MOSFETs in a half-bridge from conducting at the same time, and how is that configured?",
    "Across my corpus, how do these designs keep the motor from losing sync at low speed?",
    "How is integrator anti-windup handled in the current and speed control loops?",
    "Compare how the DRV8323 and the TMC6200 approach phase-current sensing.",
    "What gate-drive configuration and current-sensing approach does the TMC6200 recommend for a 3-phase BLDC motor?",
]

def main() -> None:
    for i, q in enumerate(QUERIES, 1):
        memory.clear()  # empty index -> search_knowledge returns nothing
        print(f"\n########## WITHOUT-INDEX Q{i} ##########")
        try:
            ans = asyncio.run(agent7.run(q))
        except Exception as e:
            ans = f"[run error: {type(e).__name__}: {e}]"
        print(f"\n@@@ Q{i} WITHOUT-INDEX ANSWER:\n{ans}\n")

if __name__ == "__main__":
    main()
