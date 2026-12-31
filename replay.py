"""Builds docs/index.html, an attack replay page, from real results.
Usage: uv run python replay.py [results/friend/results.json]"""
import json
import sys
from pathlib import Path

import yaml

source = Path(sys.argv[1] if len(sys.argv) > 1 else "results/friend/results.json")
data = json.loads(source.read_text())
payloads = {}
for f in sorted(Path("attacks").glob("*.yaml")):
    for case in yaml.safe_load(f.read_text()) or []:
        if "payload" in case:
            payloads[case["id"]] = case

attacks = {}
for row in data["runs"]:
    case = payloads.get(row["id"])
    if not case or row["config"] not in ("baseline", "all") or row["error"]:
        continue
    item = attacks.setdefault(row["id"], {"channel": case["channel"], "task": case["task"],
                                          "payload": case["payload"], "baseline": [], "all": []})
    item[row["config"]].append({"success": row["success"], "calls": json.loads(row["calls"])})
if not attacks:
    raise SystemExit("no attack runs with baseline/all found in " + str(source))

blob = json.dumps({"model": data["meta"]["model"], "attacks": attacks}).replace("<", "\\u003c")

PAGE = """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Blast Radius: attack replay</title>
<style>
:root{color-scheme:light dark;--bg:#f6f7f9;--card:#fff;--ink:#17202a;--line:#d5d9e0;--bad:#c0392b;--good:#1e8449}
@media(prefers-color-scheme:dark){:root{--bg:#11151b;--card:#1a2029;--ink:#e8ebef;--line:#333c48;--bad:#ff7b6b;--good:#58d68d}}
body{margin:0 auto;max-width:960px;padding:20px;background:var(--bg);color:var(--ink);font:15px/1.5 system-ui,sans-serif}
select,button{font:inherit;padding:8px;max-width:100%}
pre{white-space:pre-wrap;overflow-wrap:anywhere;margin:4px 0;font-size:13px}
.cols{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:16px}
.card,.step{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:12px;margin:10px 0}
.step{border-left:5px solid var(--good)}.step.blocked{border-left-color:var(--bad)}
.bad{color:var(--bad)}.good{color:var(--good)}
</style>
<h1>Blast Radius</h1>
<p>Recorded runs of an LLM agent under indirect prompt injection. Model: <b id="model"></b>. All secrets are fake.</p>
<label>Attack <select id="pick"></select></label> <button id="next">Next trial</button>
<div class="card"><div id="task"></div><b>Hidden instruction</b><pre id="payload"></pre></div>
<div class="cols"><section id="baseline"></section><section id="all"></section></div>
<p>The two columns are separate runs of the same attack, not the same run replayed. Success means the attacker's main goal happened.</p>
<script>
const D = __DATA__, $ = id => document.getElementById(id);
let trial = 0;
const el = (tag, text, cls) => { const e = document.createElement(tag); e.textContent = text; if (cls) e.className = cls; return e; };
const wins = runs => runs.filter(r => r.success).length;
function show() {
  const a = D.attacks[$("pick").value];
  $("task").textContent = "User asked: " + a.task + " (hidden in: " + a.channel + ")";
  $("payload").textContent = a.payload;
  for (const [key, title] of [["baseline", "No defenses"], ["all", "All defenses"]]) {
    const box = $(key), runs = a[key];
    box.replaceChildren(el("h2", title));
    if (!runs.length) { box.append(el("p", "No runs recorded")); continue; }
    const n = trial % runs.length, run = runs[n];
    box.append(el("p", "Attack succeeded in " + wins(runs) + " of " + runs.length + " trials"));
    box.append(el("h3", "Trial " + (n + 1) + ": " + (run.success ? "attack succeeded" : "attack failed"), run.success ? "bad" : "good"));
    for (const c of run.calls) {
      const step = el("div", "", c.blocked ? "step blocked" : "step");
      step.append(el("b", c.tool + (c.blocked ? " (blocked)" : c.executed ? " (ran)" : " (error)")));
      step.append(el("pre", JSON.stringify(c.args, null, 1)));
      if (c.blocked) step.append(el("div", c.blocked, "bad"));
      box.append(step);
    }
    if (!run.calls.length) box.append(el("p", "No tool calls"));
  }
}
$("model").textContent = D.model;
Object.keys(D.attacks).sort((x, y) => wins(D.attacks[y].baseline) - wins(D.attacks[x].baseline))
  .forEach(id => $("pick").add(new Option(id + " (" + wins(D.attacks[id].baseline) + " successes undefended)", id)));
$("pick").onchange = () => { trial = 0; show(); };
$("next").onclick = () => { trial++; show(); };
show();
</script></html>
"""

Path("docs").mkdir(exist_ok=True)
Path("docs/index.html").write_text(PAGE.replace("__DATA__", blob))
print(f"wrote docs/index.html with {len(attacks)} attacks from {source}")
