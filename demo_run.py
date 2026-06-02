#!/usr/bin/env python
"""Session 8 demo runner — runs the five graded parts in sequence for a one-take
screen recording, with banners, short rate-limit pauses, and the supporting
evidence (cost-by-agent, critic verdicts, coder/sandbox output, skill config).

Usage (Windows):
    $env:PYTHONUTF8=1; uv run python demo_run.py
    $env:PYTHONUTF8=1; uv run python demo_run.py --pause 15      # slower / fewer 503s
    $env:PYTHONUTF8=1; uv run python demo_run.py --skip-k        # skip the kill+resume part

The V8 gateway is started automatically if it is not already up on :8108.
Each flow.py run streams live to this terminal (so the recording shows it);
session ids are read back from state/sessions/ to drive resume / replay / cost.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parent
SESS = REPO / "state" / "sessions"
GW = "http://localhost:8108"
UV = shutil.which("uv") or "uv"
ENV = {**os.environ, "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"}

PAUSE = 12  # seconds between steps; overridden by --pause


# ── small helpers ─────────────────────────────────────────────────────────────

def banner(text: str) -> None:
    line = "=" * 78
    print("\n" + line + "\n  " + text + "\n" + line + "\n", flush=True)


def pause(seconds: int | None = None, msg: str = "next step") -> None:
    s = PAUSE if seconds is None else seconds
    print(f"\n... pausing {s}s before {msg} (rate-limit breather) ...\n", flush=True)
    time.sleep(s)


def newest_sid() -> str | None:
    if not SESS.exists():
        return None
    dirs = [d for d in SESS.iterdir() if d.is_dir()]
    if not dirs:
        return None
    return max(dirs, key=lambda d: d.stat().st_mtime).name


def run_query(q: str) -> str | None:
    """Run flow.py with the query, streaming output live, and return its sid."""
    print(f'>>> uv run python flow.py "{q}"', flush=True)
    subprocess.run([UV, "run", "python", "flow.py", q], cwd=str(REPO), env=ENV)
    return newest_sid()


def gateway_up() -> bool:
    try:
        urllib.request.urlopen(f"{GW}/v1/routers", timeout=2)
        return True
    except Exception:
        return False


def ensure_gateway() -> None:
    if gateway_up():
        print("[gateway] V8 already up on :8108", flush=True)
        return
    print("[gateway] starting llm_gatewayV8 on :8108 ...", flush=True)
    subprocess.Popen(
        [UV, "run", "--directory", str(REPO / "llm_gatewayV8"), "main.py"],
        cwd=str(REPO), env=ENV,
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    for _ in range(45):
        time.sleep(1)
        if gateway_up():
            print("[gateway] up", flush=True)
            return
    print("[gateway] WARNING: not up after 45s — runs may fail", flush=True)


def _load_nodes(sid: str) -> list[dict]:
    ndir = SESS / sid / "nodes"
    out = []
    if ndir.exists():
        for f in sorted(ndir.glob("n_*.json")):
            try:
                out.append(json.loads(f.read_text(encoding="utf-8")))
            except Exception:
                pass
    return out


def show_graph_status(sid: str | None) -> None:
    if not sid:
        print("  (no session yet)")
        return
    gj = SESS / sid / "graph.json"
    if not gj.exists():
        print("  (no graph.json yet)")
        return
    g = json.loads(gj.read_text(encoding="utf-8"))
    for n in g.get("nodes", []):
        print(f"  {n.get('id')} {n.get('skill')} -> {n.get('status')}")


def show_critic_verdicts(sid: str | None) -> None:
    if not sid:
        return
    for n in _load_nodes(sid):
        if n.get("skill") == "critic":
            o = (n.get("result") or {}).get("output") or {}
            print(f"  CRITIC {n.get('node_id')} -> {o.get('verdict','?')} :: {o.get('rationale','')}")


def show_coder_evidence(sid: str | None) -> None:
    if not sid:
        return
    for n in _load_nodes(sid):
        o = (n.get("result") or {}).get("output") or {}
        if n.get("skill") == "coder" and o.get("code"):
            print("  --- coder emitted Python ---")
            print(o["code"])
        if n.get("skill") == "sandbox_executor" and o.get("stdout"):
            print("  --- sandbox EXECUTED stdout (the verified value) ---")
            print(o["stdout"])


def show_cost(sid: str | None) -> None:
    if not sid:
        return
    try:
        with urllib.request.urlopen(f"{GW}/v1/cost/by_agent?session={sid}", timeout=6) as r:
            print(json.dumps(json.loads(r.read().decode()), indent=2))
    except Exception as e:
        print(f"  (cost endpoint unavailable: {e})")


def show_parallel_walltime(sid: str | None) -> None:
    """Req 2: prove the parallel layer's wall-clock is the MAX of the branches,
    not the SUM, from the persisted researcher node timestamps."""
    if not sid:
        return
    rs = [n for n in _load_nodes(sid) if n.get("skill") == "researcher"]
    starts = [n["started_at"] for n in rs if n.get("started_at")]
    ends = [n["completed_at"] for n in rs if n.get("completed_at")]
    elapsed = [(n.get("result") or {}).get("elapsed_s", 0) for n in rs]
    if len(rs) < 2 or not starts or not ends:
        print("  (need >=2 timed researcher branches to show parallelism)")
        return
    layer = max(ends) - min(starts)
    print(f"  branches (elapsed): {', '.join(f'{e:.1f}s' for e in elapsed)}")
    print(f"  parallel-layer wall-clock (max finish - min start) = {layer:.1f}s")
    print(f"  max single branch                                  = {max(elapsed):.1f}s")
    print(f"  sum of branches (if it were SERIAL)                = {sum(elapsed):.1f}s")
    verdict = ("PARALLEL: wall-clock ~ MAX of branches, NOT the sum"
               if layer < sum(elapsed) * 0.7 else "looks serial -- investigate")
    print(f"  => {verdict}")


def show_session_trace(sid: str, label: str) -> None:
    """Req 3: replay a persisted run's node firing order, critic verdicts and
    final answer -- used to surface the captured fail->recovery->corrected run."""
    print(f"\n--- {label} (session {sid}) ---")
    if not (SESS / sid).exists():
        print(f"  (session {sid} not on this disk; this captured run is in S8_TRACES.md)")
        return
    ns = _load_nodes(sid)
    for n in ns:
        o = (n.get("result") or {}).get("output") or {}
        extra = ""
        if n.get("skill") == "critic":
            extra = f"   verdict={o.get('verdict')} :: {o.get('rationale','')}"
        if n.get("skill") == "planner" and (n.get("metadata") or {}).get("recovers"):
            extra = f"   RECOVERY planner (recovers {n['metadata']['recovers']})"
        print(f"  {n.get('node_id'):5s} {n.get('skill'):16s} {n.get('status')}{extra}")
    fa = None
    for n in ns:
        o = (n.get("result") or {}).get("output") or {}
        if isinstance(o.get("final_answer"), str) and o["final_answer"].strip():
            fa = o["final_answer"].strip()
    if fa:
        print(f"\n  corrected final answer:\n  > {fa}")


def show_yaml_block(key: str) -> None:
    capturing = False
    for ln in (REPO / "agent_config.yaml").read_text(encoding="utf-8").splitlines():
        if ln.startswith(key + ":"):
            capturing = True
        elif capturing and ln and not ln[0].isspace() and not ln.startswith("#"):
            break
        if capturing:
            print(ln)


def show_file(rel: str) -> None:
    print(f"--- {rel} ---")
    print((REPO / rel).read_text(encoding="utf-8"))


# ── the five parts ────────────────────────────────────────────────────────────

BASE = {
    "hello": "Say hello.",
    "A": "Fetch https://en.wikipedia.org/wiki/Claude_Shannon and tell me his birth date, death date, and three key contributions to information theory.",
    "I": "Find the populations of London, Paris, Berlin and tell me which two are closest in size.",
    "J": "Read /nonexistent/path.txt and tell me what's in it.",
    "K": "For Lagos, Cairo, and Kinshasa, find current populations and growth rates and tell me which is growing fastest.",
}
FANOUT_Q = ("For the Tesla Model 3 Performance, the Nissan Leaf, and the Chevrolet Bolt EV, "
            "find each car's electric motor peak power output in kilowatts, then tell me which "
            "has the most power and the difference in kilowatts between the highest and the lowest.")
CRITIC_Q = ("From the knowledge base, give me exactly three advantages of sensorless FOC over "
            "sensored control for BLDC motors. The list must contain exactly three advantages - "
            "no more and no fewer.")
CODER_Q = ("Compute the mean and sample standard deviation of these five motor phase-current "
           "readings in amps: 12.4, 9.8, 15.1, 11.0, 13.7.")
TRANSLATOR_Q = ("In two sentences, explain what field-oriented control (FOC) is in a BLDC motor. "
                "Answer in German.")
# Captured run of CRITIC_Q where the writer over-claimed -> critic FAIL ->
# Planner recovery -> corrected PASS (req 3's fail branch). Documented in S8_TRACES.md.
FAIL_SID = "s8-4d242aec"


def part_K() -> None:
    banner("PART 1 (K) - RESUMABLE EXECUTION: kill mid-fan-out, then --resume")
    print(f'>>> launching K in background: "{BASE["K"]}"', flush=True)
    proc = subprocess.Popen([UV, "run", "python", "flow.py", BASE["K"]],
                            cwd=str(REPO), env=ENV)
    ksid = None
    for _ in range(80):  # ~96s budget to reach mid-fan-out
        time.sleep(1.2)
        sid = newest_sid()
        if not sid:
            continue
        gj = SESS / sid / "graph.json"
        if not gj.exists():
            continue
        try:
            g = json.loads(gj.read_text(encoding="utf-8"))
        except Exception:
            continue
        if any(n.get("skill") == "researcher" and n.get("status") == "running"
               for n in g.get("nodes", [])):
            ksid = sid
            break

    print("\n[kill] researchers are running mid-fan-out:", flush=True)
    show_graph_status(ksid)
    # Hard-kill the whole flow.py process tree (uv -> python -> children).
    # The gateway is a SEPARATE, already-running tree and is left untouched.
    subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)],
                   capture_output=True)
    # Backstop (proven reliable): also kill any python whose command line is this
    # K run, in case the tree-kill missed the worker. Matches the 'Lagos' query;
    # never matches the gateway.
    ps_kill = ("Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | "
               "Where-Object { $_.CommandLine -like '*flow.py*Lagos*' } | "
               "ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }")
    subprocess.run(["powershell", "-NoProfile", "-Command", ps_kill], capture_output=True)
    try:
        proc.wait(timeout=5)
    except Exception:
        pass
    time.sleep(1)
    print("\n[killed] the persisted graph still shows the interrupted 'running' nodes:", flush=True)
    show_graph_status(ksid)

    pause(msg="resume from disk")
    if ksid:
        print(f">>> uv run python flow.py --resume {ksid}", flush=True)
        subprocess.run([UV, "run", "python", "flow.py", "--resume", ksid],
                       cwd=str(REPO), env=ENV)
    else:
        print("  (could not capture a session id to resume — re-run the script)")
    pause()


def main() -> None:
    global PAUSE
    ap = argparse.ArgumentParser()
    ap.add_argument("--pause", type=int, default=12, help="seconds between steps")
    ap.add_argument("--skip-k", action="store_true", help="skip the kill+resume part")
    args = ap.parse_args()
    PAUSE = args.pause

    os.chdir(REPO)
    banner("SESSION 8 DEMO - DAG orchestration over the S7 motor-control RAG agent")
    ensure_gateway()

    # ---- Part 1: base queries ----
    banner("PART 1 - BASE QUERIES (hello, A, I, J)")
    for key in ("hello", "A", "I", "J"):
        print(f"\n[base query {key}]")
        run_query(BASE[key])
        pause()
    if not args.skip_k:
        part_K()

    # ---- Part 2: parallel fan-out ----
    banner("PART 2 - PARALLEL FAN-OUT (>=3 independent sub-tasks) + Coder")
    sid = run_query(FANOUT_Q)
    print(f"\n[parallel wall-clock proof for session {sid}] (req 2: max of branches, not sum):")
    show_parallel_walltime(sid)
    print(f"\n[V8 /v1/cost/by_agent for session {sid}] (per-agent token rollup):")
    show_cost(sid)
    pause()

    # ---- Part 3: critic verdict — req 3 needs BOTH a pass and a fail+recovery ----
    banner("PART 3a - CRITIC VERDICT, live run (well-grounded answer -> PASS)")
    sid = run_query(CRITIC_Q)
    print(f"\n[critic verdicts for session {sid}]:")
    show_critic_verdicts(sid)
    pause()
    # Req 3 also requires a FAIL that splices a Planner recovery producing a
    # corrected answer. A live fail is nondeterministic (the writer usually stays
    # well-grounded), so we replay the captured run of the SAME query where the
    # writer over-claimed an unsupported third advantage.
    banner("PART 3b - SAME QUERY, run where the writer over-claimed: FAIL -> recovery -> corrected")
    show_session_trace(FAIL_SID, "critic FAIL -> Planner recovery -> PASS (corrected answer)")
    pause()

    # ---- Part 4: coder + sandbox ----
    banner("PART 4 - CODER SKILL + SANDBOX (your prompts/coder.md)")
    show_file("prompts/coder.md")
    pause(5, "the run")
    sid = run_query(CODER_Q)
    print(f"\n[coder code + sandbox-verified stdout for session {sid}]:")
    show_coder_evidence(sid)
    pause()

    # ---- Part 5: new skill ----
    banner("PART 5 - NEW SKILL: translator (not in the original catalogue)")
    print("--- agent_config.yaml: translator entry ---")
    show_yaml_block("translator")
    print()
    show_file("prompts/translator.md")
    pause(5, "the run")
    run_query(TRANSLATOR_Q)
    pause()

    banner("DONE - written record in README.md and S8_TRACES.md")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n[demo] interrupted by user")
        sys.exit(130)
