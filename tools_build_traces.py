"""Fill README.md's <!--TRACES--> marker with cleaned agent traces.

A-D  <- base_ad_traces.txt
E-H + custom (with/without)  <- demo_results.md (falls back to demo_results_1.md)

Run: uv run python tools_build_traces.py
"""
import re
from pathlib import Path

ROOT = Path(__file__).parent
README = ROOT / "README.md"
AD = ROOT / "base_ad_traces.txt"
DEMO = ROOT / "demo_results.md"
if not DEMO.exists():
    DEMO = ROOT / "demo_results_1.md"

NOISE = re.compile(
    r"(INFO|HTTP Request|_client\.py|server\.py:|For more information|"
    r"ListToolsRequest|CallToolRequest|developer\.mozilla|/v1/(routers|embed|chat)|"
    # Windows asyncio interpreter-shutdown noise from the multi-run capture driver:
    r"Exception ignored in|Traceback \(most recent|proactor_events|base_subprocess|"
    r"windows_utils|ResourceWarning|_warn\(|I/O operation on closed pipe|info\.append\(|"
    r"raise ValueError|ValueError: I/O|cpython-3\.\d+|asyncio)")

def clean(body: str) -> str:
    out, blanks = [], 0
    for ln in body.splitlines():
        s = ln.strip()
        if NOISE.search(ln) or (s and set(s) <= {"^"}):  # drop noise + caret-only lines
            continue
        if not s:
            blanks += 1
            if blanks > 1:
                continue
        else:
            blanks = 0
        out.append(ln.rstrip())
    return "\n".join(out).strip()

def details(summary: str, body: str) -> str:
    return f"<details>\n<summary>{summary}</summary>\n\n```text\n{clean(body)}\n```\n</details>\n"

# --- A-D ---
ad_text = AD.read_text(encoding="utf-8", errors="replace")
ad_summ = {
    "A": "A — fetch Claude Shannon; extract birth/death + 3 contributions (artifact attach)",
    "B": "B — 3 Tokyo activities + Saturday weather → recommendation (multi-goal)",
    "C-Run1": "C Run 1 — store mom's birthday + reminders (durable memory write)",
    "C-Run2": "C Run 2 — recall mom's birthday in a fresh process",
    "D": "D — asyncio best practices: read top results, synthesize agreed advice",
}
ad_blocks = []
for p in ad_text.split("########## BASE QUERY ")[1:]:
    lines = p.splitlines()
    label = lines[0].replace("#", "").strip()
    body = []
    for ln in lines[1:]:
        if ln.startswith("@@@"):
            break
        body.append(ln)
    ad_blocks.append((ad_summ.get(label, label), "\n".join(body)))

# --- demo sections (split on ==== banners) ---
demo_lines = DEMO.read_text(encoding="utf-8", errors="replace").splitlines()
sections = []
i = 0
bar = re.compile(r"^={10,}$")
while i < len(demo_lines):
    if bar.match(demo_lines[i]) and i + 2 < len(demo_lines):
        title = demo_lines[i + 1].strip()
        j = i + 3
        body = []
        while j < len(demo_lines) and not bar.match(demo_lines[j]):
            body.append(demo_lines[j])
            j += 1
        sections.append((title, "\n".join(body)))
        i = j
    else:
        i += 1

def pick(pred):
    return [(t, b) for t, b in sections if pred(t) and b.strip()]

eh_titles = ["E  -", "F (Run 1)", "F (Run 2)", "G  -", "H  -"]
eh = [(t, b) for key in eh_titles for t, b in sections if t.startswith(key) and b.strip()]
with_idx = pick(lambda t: t.startswith("Custom Q") and "(WITH index)" in t)
without_idx = pick(lambda t: t.startswith("Custom Q") and "(WITHOUT index)" in t)

parts = ["### Base queries A–D\n"]
parts += [details(s, b) for s, b in ad_blocks]
parts.append("\n### Base queries E–H\n")
parts += [details(t, b) for t, b in eh]
parts.append("\n### Custom queries — WITH the index (grounded)\n")
parts += [details(t, b) for t, b in with_idx]
parts.append("\n### Custom queries — WITHOUT the index (no-corpus comparison)\n")
parts += [details(t, b) for t, b in without_idx]

traces_md = "\n".join(parts)
readme = README.read_text(encoding="utf-8")
# Idempotent: drop any previously generated traces block, then insert fresh before Guardrails.
readme = re.sub(r"<!--TRACES-->|### Base queries .–D.*?(?=## Guardrails \(graded\))",
                "", readme, flags=re.S)
readme = readme.replace("## Guardrails (graded)", traces_md + "\n## Guardrails (graded)")
README.write_text(readme, encoding="utf-8")
print(f"Inserted: {len(ad_blocks)} A-D, {len(eh)} E-H, {len(with_idx)} custom-with, {len(without_idx)} custom-without")
