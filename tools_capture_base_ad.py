"""Capture base queries A-D traces (E-H + custom are already in demo_results_1.md).

Run: PYTHONUTF8=1 uv run python tools_capture_base_ad.py > base_ad_traces.txt 2>&1
Preserves the corpus index (snapshots state/ and restores it at the end).
"""
import asyncio
import shutil
from pathlib import Path

import agent7
import memory

ROOT = Path(__file__).parent
STATE = ROOT / "state"
SNAP = ROOT / "_ad_corpus_snap"

# (label, clear_state_first, query)  -- C is two runs sharing state (durable memory)
RUNS = [
    ("A", True, "Fetch https://en.wikipedia.org/wiki/Claude_Shannon and tell me his birth date, death date, and three key contributions to information theory."),
    ("B", True, "Find 3 family-friendly things to do in Tokyo this weekend. Check Saturday's weather forecast there and tell me which one is most appropriate."),
    ("C-Run1", True, "My mom's birthday is 15 May 2026. Remember that and give me a calendar reminder for two weeks before and on the day."),
    ("C-Run2", False, "When is mom's birthday?"),
    ("D", True, "Search for Python asyncio best practices, read the top 3 results, and give me a short numbered list of the advice they agree on."),
]


def main() -> None:
    if SNAP.exists():
        shutil.rmtree(SNAP)
    if STATE.exists():
        shutil.copytree(STATE, SNAP)  # preserve corpus index
    try:
        for label, clear, q in RUNS:
            if clear:
                memory.clear()
            print(f"\n\n########## BASE QUERY {label} ##########", flush=True)
            try:
                ans = asyncio.run(agent7.run(q))
            except Exception as e:
                ans = f"[run error: {type(e).__name__}: {e}]"
            print(f"\n@@@ {label} FINAL:\n{ans}", flush=True)
    finally:
        if STATE.exists():
            shutil.rmtree(STATE)
        if SNAP.exists():
            shutil.copytree(SNAP, STATE)
            shutil.rmtree(SNAP)
        print("\n[capture] corpus index restored.", flush=True)


if __name__ == "__main__":
    main()
