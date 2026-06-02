# Session 8 — Demo runbook (for the YouTube recording)

Record these in order; each maps to a graded part. Keep two terminals open.

**Terminal A — gateway (leave running):**
```powershell
uv run --directory llm_gatewayV8 main.py        # V8 on :8108
```

**Terminal B — agent.** Set UTF-8 once per session:
```powershell
$env:PYTHONUTF8 = 1
```

### Part 1 — base queries (hello, A, I, J, K)
```powershell
uv run python flow.py "Say hello."
uv run python flow.py "Fetch https://en.wikipedia.org/wiki/Claude_Shannon and tell me his birth date, death date, and three key contributions to information theory."
uv run python flow.py "Find the populations of London, Paris, Berlin and tell me which two are closest in size."
uv run python flow.py "Read /nonexistent/path.txt and tell me what's in it."
```
**K (kill + resume)** — start it, Ctrl-C (or kill) while the 3 researchers are running, then resume:
```powershell
uv run python flow.py "For Lagos, Cairo, and Kinshasa, find current populations and growth rates and tell me which is growing fastest."
# ... interrupt mid-fan-out ...
uv run python flow.py --resume <sid>            # sid printed at the top of the run
```

### Part 2 — parallel fan-out (≥ 3 independent sub-tasks)
```powershell
uv run python flow.py "For the Tesla Model 3 Performance, the Nissan Leaf, and the Chevrolet Bolt EV, find each car's electric motor peak power output in kilowatts, then tell me which has the most power and the difference in kilowatts between the highest and the lowest."
```
Then show per-agent cost (V8 feature) for that session id:
```powershell
curl "http://localhost:8108/v1/cost/by_agent?session=<sid>"
```

### Part 3 — Critic verdict (fail → re-plan → pass)
```powershell
uv run python flow.py "From the knowledge base, give me exactly three advantages of sensorless FOC over sensored control for BLDC motors. The list must contain exactly three advantages - no more and no fewer."
```
Point at the trace: `critic n:3 = fail` → recovery planner → `critic n:8 = pass`.

### Part 4 — Coder + sandbox (your filled-in `prompts/coder.md`)
```powershell
uv run python flow.py "Compute the mean and sample standard deviation of these five motor phase-current readings in amps: 12.4, 9.8, 15.1, 11.0, 13.7."
```
Show `prompts/coder.md`, then `replay.py <sid>` — the coder's `code`, the sandbox's executed
stdout (2.1036), and that the final answer uses the verified value.

### Part 5 — new skill `translator`
```powershell
uv run python flow.py "In two sentences, explain what field-oriented control (FOC) is in a BLDC motor. Answer in German."
```
Show the new `translator:` entry in `agent_config.yaml` and `prompts/translator.md`.

### Inspect any run
```powershell
uv run python replay.py <sid>
# raw state: state/sessions/<sid>/graph.json  +  nodes/*.json
```
