# EAG V3 — Session 8: Multi-Agent DAG Orchestration (GRAPHS!)

> 📹 **Demo video:** https://youtu.be/-IS63VIXzo8
> 🌿 This is the **`assignment-8`** branch. Session 7 (the RAG agent) lives on `main`; its
> README is preserved here as **[`README_S7.md`](README_S7.md)** and the corpus manifest as
> **[`CORPUS_MANIFEST.md`](CORPUS_MANIFEST.md)**.

The Session-7 single-loop agent (Memory · Perception · Decision · Action) becomes a **growing
directed-acyclic graph of specialised skills**. A **Planner** emits a small DAG; an **Executor**
runs every node whose predecessors are complete, **in parallel** via `asyncio.gather`; skills emit
successors so the graph grows at runtime; every node's state is **persisted** so a killed run can
**resume**. Each node is a typed skill (`prompt` + allowed MCP tools + temperature) defined by a
YAML entry — there is no Python class per skill.

The agent runs over the **same 56-document BLDC/FOC motor-control corpus and FAISS index** built in
Session 7 — the `retriever` skill queries it unchanged (S7's indexing investment carries forward).

---

## Assignment deliverables — and how this repo satisfies them

| # | Requirement | Status | Evidence |
|---|---|---|---|
| 1 | Pass the 5 base queries (**hello, A, I, J, K**) verbatim, within bounds | ✅ all pass | [`S8_TRACES.md`](S8_TRACES.md) §base queries |
| 2 | **parallel fan-out** (≥ 3 concurrent nodes) + **wall-clock = max, not sum** | ✅ 3 researchers concurrent; wall-clock 26.8 s ≈ max vs 69.0 s sum | §Deliverable #2 below |
| 3 | **Critic verdict** on a verifiable property — **both a pass AND a fail+recovery** across two runs | ✅ pass (`s8-dcd9a3bd`) **and** fail→recovery→corrected (`s8-4d242aec`) | §Deliverable #3 below |
| 4 | **Fill the Coder skill** — emit Python the sandbox runs | ✅ `prompts/coder.md`; sandbox executes; formatter uses the **verified** stdout | §Deliverable #4 below (`s8-1d28b13d`) |
| 5 | **Add one new skill** (YAML + prompt); Executor edits must be reportable generic mechanisms | ✅ **`translator`** (YAML+prompt only) + 2 reported generic Executor mechanisms; recovery tests 22/22 | §"Reportable orchestrator changes" + §Deliverable #5 below (`s8-bf7a702f`) |
| 6 | YouTube demo showing 1–5 | ✅ [youtu.be/-IS63VIXzo8](https://youtu.be/-IS63VIXzo8) | link at top |
| 7 | README showing 1–5 via logs | ✅ this file + [`Assignment_8_demo.md`](Assignment_8_demo.md) (full end-to-end run) + [`S8_TRACES.md`](S8_TRACES.md) (per-deliverable traces) | — |

---

## Architecture — what Session 8 adds

The S7 cognitive loop is replaced by a graph runtime. The **seven S7 modules are carried over**;
only `flow.py` and the skill layer are new.

| File | Role |
|---|---|
| `flow.py` | Orchestrator: `Graph` (NetworkX `DiGraph`) + `Executor` (ready-set loop, `asyncio.gather`, growth, persistence, resume) + CLI |
| `skills.py` | `Skill` / `SkillRegistry`, `render_prompt` (MEMORY HITS + INPUTS), `run_skill`, `parse_skill_json` |
| `agent_config.yaml` | Skill catalogue (prompt, tools_allowed, temperature, `internal_successors`, `critic`) |
| `prompts/*.md` | One system prompt per skill |
| `persistence.py` | `SessionStore`: `state/sessions/<sid>/` → `graph.json` + per-node JSON, atomic `os.replace`, resume |
| `recovery.py` | `classify_failure` (transient / validation_error / upstream_failure) + critic-fail splice |
| `mcp_runner.py` | Multi-turn tool-use loop over the **S7 `mcp_server.py`** (one stdio session per node) |
| `sandbox.py` | Subprocess Python runner for the `sandbox_executor` |
| `llm_gatewayV8/` | LLM Gateway **V8** on **:8108** — `agent`/`session` tagging, `/v1/chat/batch`, `/v1/cost/by_agent`, `/v1/embed`, retry-on-5xx |

**Carried over from Session 7 (the tool-blindness contract depends on these):**
`perception.py`, `decision.py`, `action.py`, `artifacts.py`, `vector_index.py` are **byte-identical**
to S7. `memory.py` and `mcp_server.py` are the S7-superset versions from this project (they keep the
RAG tools `search_knowledge` / `index_document` and the FAISS read path), so the `retriever` skill
queries the **existing** `state/index.faiss` (768-dim nomic) with no re-index.

**Architectural invariant (graded, still holds):** Perception's SYSTEM prompt contains **zero MCP
tool names** — `grep` finds tool names in `perception.py` only inside code comments, never the prompt.

### Reportable orchestrator changes (requirement 5)

The assignment's rule: adding a skill is a YAML + prompt edit; *"the orchestrator should not need
modification; if it does, the modification is reportable,"* and *"touching the Executor for anything
but a new generic mechanism is a bug."* Adding the **`translator` skill itself was YAML + prompt
only**. Beyond that I made **two `flow.py` (Executor) edits — both are new GENERIC mechanisms (not
skill-specific), so they are reportable improvements, not bugs**, and the recovery classifier still
passes all its tests:

- **Generic terminal capture** (`flow.py`). The executor previously captured `final_answer` only
  from a node named `formatter`. It now captures `final_answer` from **any** terminal skill that
  emits it — a generic notion of "terminal," not a translator special-case. This is what lets the
  new `translator` end a run without an extra pass-through Formatter.
- **Verify-then-consume rewiring** (`flow.py`). When a `sandbox_executor` is spliced onto a Coder
  (any Coder), the Coder's downstream consumers are rewired to also read the sandbox's **verified
  stdout** instead of the Coder's self-reported `summary` (LLM hand-arithmetic). This closed a real
  correctness hole — observed a std-dev where the summary said 2.074 but the executed value was
  2.1036. `formatter.md` / `translator.md` are told to trust the executed value.

**Recovery classifier unchanged and green:** `recovery.py` was not modified; `tests/test_recovery.py`
**passes 22/22** after the two Executor edits above.

---

## Setup & run (Windows)

**Prerequisites**
- [`uv`](https://docs.astral.sh/uv/) (Python 3.11)
- **Ollama** with the embedding model: `ollama pull nomic-embed-text` (serves on `:11434`)
- A `.env` in the repo root (git-ignored). The V8 gateway auto-discovers it. Minimum:
  ```
  GEMINI_API_KEY=...
  GEMINI_MODEL=gemini-3.1-flash-lite
  TAVILY_API_KEY=...                 # web search (DDG is the fallback)
  OLLAMA_URL=http://localhost:11434
  EMBED_ORDER=ollama
  EMBED_OLLAMA_MODEL=nomic-embed-text
  ```
  Only Gemini chat + Tavily are configured here, so `llm_gatewayV8/agent_routing.yaml` pins every
  skill to `gemini` (restore the shipped groq/github pins if you add those keys).

**1. Install** (the agent and the gateway have separate environments):
```powershell
uv sync
uv sync --directory llm_gatewayV8
```

**2. Start the V8 gateway** (port 8108 — start it manually once so you can see stderr):
```powershell
uv run --directory llm_gatewayV8 main.py
# health: curl http://localhost:8108/v1/routers
```
`gateway.py` will also auto-launch it on first use if it is not already up.

**3. Run the agent** — `PYTHONUTF8=1` is **required** on Windows (crawl4ai / box-drawing prints,
and the sandbox child process):
```powershell
$env:PYTHONUTF8=1
uv run python flow.py "Say hello."
```
A run prints the node firing order and the final answer, and writes
`state/sessions/<sid>/`. Walk a session with `uv run python replay.py <sid>`.

**Resume a killed run:**
```powershell
$env:PYTHONUTF8=1
uv run python flow.py --resume <sid>     # query is read back from query.txt
```

> **Windows fixes applied** (the starting code assumed POSIX): `sandbox.py` keeps `SystemRoot` &
> friends in the child env (without it the child Python won't start) and forces UTF-8; `mcp_runner.py`
> passes a UTF-8 env to the MCP subprocess. Proactor event loop (3.11 default) is required for stdio
> MCP and is left as-is.

---

## Deliverables in detail

The **full end-to-end run of all five parts** (one `demo_run.py` pass — the same run recorded for the
video) is captured in **[`Assignment_8_demo.md`](Assignment_8_demo.md)**; per-deliverable node-by-node
traces are in **[`S8_TRACES.md`](S8_TRACES.md)**. Each part below has a one-line summary and a
**dropdown with the raw log** from that run.

### 1 — Base queries (hello, A, I, J, K)
All five pass as small bounded DAGs; **K** is SIGKILL'd mid-fan-out and resumed from disk.

<details><summary><b>hello</b> — minimal DAG (planner → formatter)</summary>

```
session s8-630f1487  ─  query: Say hello.
[memory.read] 8 hit(s) visible to every skill this run
[n:1] planner            complete (2.9s)
[n:2] formatter          complete (4.0s)
FINAL: Hello! How can I help you today?
```
</details>

<details><summary><b>A</b> — Shannon Wikipedia: researcher → distiller → critic → formatter</summary>

```
session s8-86591dbf  ─  query: Fetch https://en.wikipedia.org/wiki/Claude_Shannon and tell me his birth date, death date, and three key contributions to information theory.
[n:1] planner            complete (3.4s)
[n:2] researcher         complete (21.7s)
[n:3] distiller          complete (3.2s)
[n:4] critic             complete (3.8s)
[n:5] formatter          complete (4.1s)
FINAL: Claude Shannon was born on April 30, 1916, and passed away on February 24, 2001. His three key contributions to information theory include:
1. Establishing the field of information theory with his seminal 1948 paper, 'A Mathematical Theory of Communication'.
2. Introducing the 'bit' as the fundamental unit of information.
3. Developing the noisy-channel coding theorem.
```
</details>

<details><summary><b>I</b> — three city populations: parallel fan-out → coder → sandbox → formatter</summary>

```
session s8-3771c4c5  ─  query: Find the populations of London, Paris, Berlin and tell me which two are closest in size.
[n:1] planner            complete (3.6s)
[n:2] researcher         complete (27.8s)
[n:3] researcher         complete (19.0s)
[n:4] researcher         complete (30.9s)
[n:5] coder              complete (3.8s)
[n:7] sandbox_executor   complete (0.3s)
[n:6] formatter          complete (3.3s)
FINAL: Based on the provided data, the approximate populations of the three cities are as follows:
* London: 9,100,000 (Greater London)
* Paris: 7,142,540 (Grand Paris Metropolis)
* Berlin: 3,900,000
Comparing these figures, the two cities closest in size are London and Paris, with a population difference of approximately 1,957,460.
```
</details>

<details><summary><b>J</b> — graceful failure on a nonexistent file</summary>

```
session s8-b76f1281  ─  query: Read /nonexistent/path.txt and tell me what's in it.
[n:1] planner            complete (3.1s)
[n:2] coder              complete (4.0s)
[n:4] sandbox_executor   complete (0.2s)
[n:3] formatter          complete (3.6s)
FINAL: The file /nonexistent/path.txt does not exist, therefore it cannot be read.
```
</details>

<details><summary><b>K</b> — resumable: SIGKILL mid-fan-out, then <code>--resume</code></summary>

```
session s8-4f988a4d  ─  query: For Lagos, Cairo, and Kinshasa, find current populations and growth rates and tell me which is growing fastest.
[n:1] planner            complete (3.6s)

[kill] researchers are running mid-fan-out:
  n:1 planner -> complete
  n:2 researcher -> running
  n:3 researcher -> running
  n:4 researcher -> running
  n:5 coder -> pending
  n:6 formatter -> pending
[killed] the persisted graph still shows the interrupted 'running' nodes (identical to above)

>>> uv run python flow.py --resume s8-4f988a4d
[n:2] researcher         complete (23.8s)
[n:3] researcher         complete (26.6s)
[n:4] researcher         complete (41.1s)
[n:5] coder              complete (3.7s)
[n:7] sandbox_executor   complete (0.2s)
[n:6] formatter          complete (3.4s)
FINAL:
| City     | Estimated Population   | Estimated Annual Growth Rate |
| Kinshasa | ~18.5 million (2026)   | ~4.3%                        |
| Lagos    | ~17–21 million (2025)  | ~3.75%                       |
| Cairo    | ~10.12 million (2026)  | ~1.07%                       |
Among the three cities, Kinshasa is the fastest-growing, with an estimated annual growth rate of approximately 4.3%.
```
(On resume the planner stays `complete`; only the interrupted nodes re-run.)
</details>

### 2 — Parallel fan-out (`s8-fe45c0ef`)
> *"For the Tesla Model 3 Performance, the Nissan Leaf, and the Chevrolet Bolt EV, find each car's
> electric motor peak power output in kilowatts, then tell me which has the most power and the
> difference …"*

Three independent sub-tasks → `researcher ×3` (concurrent) → `coder` → `sandbox_executor` → formatter.
The wall-clock proof shows the parallel layer ≈ the **max** branch, not the sum.

<details><summary>raw log — fan-out + wall-clock proof (req 2) + per-agent cost</summary>

```
session s8-fe45c0ef
[n:1] planner            complete (3.8s)
[n:2] researcher         complete (19.5s)
[n:3] researcher         complete (22.6s)
[n:4] researcher         complete (26.8s)
[n:5] coder              complete (4.0s)
[n:7] sandbox_executor   complete (0.3s)
[n:6] formatter          complete (3.3s)
FINAL: Tesla Model 3 Performance 461 kW; Chevrolet Bolt EV 150 kW; Nissan Leaf 80–160 kW.
       Tesla has the highest; difference highest(461) − lowest(80, Gen-1 Leaf) = 381 kW.

[parallel wall-clock proof] (req 2: max of branches, not sum):
  branches (elapsed): 19.5s, 22.6s, 26.8s
  parallel-layer wall-clock (max finish - min start) = 26.8s
  max single branch                                  = 26.8s
  sum of branches (if it were SERIAL)                = 69.0s
  => PARALLEL: wall-clock ~ MAX of branches, NOT the sum

[V8 /v1/cost/by_agent]  planner 1 · researcher 6 (20,173 in_tok) · coder 1 · formatter 1 — all gemini, 0 errors
```
</details>

### 3 — Critic verdict: **both a pass and a fail across two runs of the same query** (req 3)
> *"From the knowledge base, give me exactly three advantages of sensorless FOC … exactly three —
> no more and no fewer."*

The verified property — *exactly three distinct, source-grounded advantages* — is one the Critic can
actually check (unlike the syllable counting the session warns about). `demo_run.py` runs the query
live (the pass) and replays the captured fail→recovery run; the splice mechanics are pinned by
`tests/test_recovery.py` (22/22).

<details><summary>PASS run (`s8-dcd9a3bd`)</summary>

```
session s8-dcd9a3bd
[n:1] planner            complete (3.6s)
[n:2] retriever          complete (15.2s)
[n:3] critic             complete (3.4s)
[n:4] formatter          complete (4.6s)
FINAL: The three advantages of sensorless FOC over sensored control for BLDC motors are: 1) the ability to operate in environments where sensors cannot be physically deployed, such as in flooded motors; 2) the ability to overcome physical constraints related to wire harness placement; and 3) the elimination of the position sensor and its associated wiring connections between the control unit and the motor.
critic n:3 -> pass :: The upstream output correctly identifies exactly three distinct advantages as requested and supports them with the provided source material.
```
</details>

<details><summary>FAIL → recovery → corrected run (`s8-4d242aec`)</summary>

```
n:1  planner     complete
n:2  retriever   complete
n:3  critic      complete   verdict=FAIL :: The input provided only explicitly mentions two advantages
                            (environmental/mechanical constraints, eliminating sensor hardware). The summary
                            infers a third advantage not explicitly stated in the provided chunks.
n:5  planner     complete   RECOVERY planner (recovers n:2)
n:6  retriever   complete
n:7  summariser  complete
n:8  critic      complete   verdict=PASS :: correctly identifies exactly three distinct advantages.
n:9  formatter   complete
corrected FINAL: 1) operation where physical sensors cannot be deployed (flooded motors);
                 2) overcomes wire-harness placement constraints;
                 3) eliminates external position/speed sensors needed to detect rotor position.
```
</details>

### 4 — Coder skill + sandbox, trust-and-verify (`s8-1d28b13d`)
> *"Compute the mean and sample standard deviation of these five motor phase-current readings …"*

The Coder emits self-contained Python; the SandboxExecutor runs it; the formatter uses the
**executed** value — a computation the formatter can't reliably do from text. `prompts/coder.md`
defines the output contract (`{"code","summary","rationale"}`); `skills.py` hands `output["code"]`
to `sandbox.run_python`.

<details><summary>raw log — coder Python + sandbox-executed stdout</summary>

```
session s8-1d28b13d  ─  query: Compute the mean and sample standard deviation of these five motor phase-current readings in amps: 12.4, 9.8, 15.1, 11.0, 13.7.
[n:1] planner            complete (3.0s)
[n:2] coder              complete (4.1s)
[n:4] sandbox_executor   complete (0.3s)
[n:3] formatter          complete (3.4s)
FINAL: For the motor phase-current readings of 12.4, 9.8, 15.1, 11.0, and 13.7 amps, the calculated mean is 12.40 amps and the sample standard deviation is 2.1036 amps.

--- coder emitted Python ---
import math
data = [12.4, 9.8, 15.1, 11.0, 13.7]
n = len(data)
mean = sum(data) / n
variance = sum((x - mean) ** 2 for x in data) / (n - 1)
stdev = math.sqrt(variance)
print(f"Mean: {mean:.2f}")
print(f"Sample Standard Deviation: {stdev:.4f}")
--- sandbox EXECUTED stdout (the verified value) ---
Mean: 12.40
Sample Standard Deviation: 2.1036
```
</details>

### 5 — New skill: `translator` (`s8-bf7a702f`)
> *"… explain what field-oriented control (FOC) is in a BLDC motor. **Answer in German.**"*

A capability no existing skill covered: render the final answer in another human language. Defined by
`agent_config.yaml` (`translator:` entry) + `prompts/translator.md`, pinned in `agent_routing.yaml`,
and taught to the Planner. It is a terminal node (emits `final_answer`).

<details><summary>raw log — retriever (corpus) → translator (terminal, German)</summary>

```
session s8-bf7a702f  ─  query: In two sentences, explain what field-oriented control (FOC) is in a BLDC motor. Answer in German.
[n:1] planner            complete (3.1s)
[n:2] retriever          complete (6.6s)
[n:3] translator         complete (3.6s)
FINAL: Die feldorientierte Regelung (FOC) steuert einen BLDC-Motor, indem sie die Statorströme mathematisch in die Komponenten iqs und ids transformiert. Durch diese gezielte Regelung der Ströme lassen sich das elektromagnetische Drehmoment präzise steuern und Funktionen wie die Feldschwächung realisieren.
```
</details>

---

## Repro / verification
```powershell
$env:PYTHONUTF8=1
uv run python -m pytest tests/test_recovery.py -q          # 22 passed (recovery + critic-splice)
uv run python flow.py "Say hello."                         # base: hello
uv run python flow.py "For the Tesla Model 3 Performance, the Nissan Leaf, and the Chevrolet Bolt EV, find each car's electric motor peak power output in kilowatts, then tell me which has the most power and the difference in kilowatts between the highest and the lowest."   # fan-out
uv run python _s8_starter/gen_traces.py                    # regenerate S8_TRACES.md
```
`state/` (memory.json + index.faiss + sessions/) is git-ignored and regenerable.
