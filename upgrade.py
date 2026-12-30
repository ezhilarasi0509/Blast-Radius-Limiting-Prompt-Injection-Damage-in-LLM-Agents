"""Run once from the project folder: adds the taint defense, per-attack results and CI."""
from pathlib import Path


def edit(path, old, new):
    p = Path(path)
    text = p.read_text()
    if new in text:
        return
    if old not in text:
        raise SystemExit(f"could not update {path}: expected text not found")
    p.write_text(text.replace(old, new, 1))


f = "defenses/pipeline.py"
edit(f, '"approval", "canary"]', '"approval", "canary", "taint"]')
edit(f, "        self.approval_requests = 0\n",
     "        self.approval_requests = 0\n        self.tainted = False\n")
edit(f, '        """Returns None to allow the call, or the reason it is blocked."""\n',
     '''        """Returns None to allow the call, or the reason it is blocked."""
        if "taint" in self.enabled:
            # Trying to read a secret file locks all outgoing actions for this run.
            if tool == "read_file" and privilege.check(tool, args, []):
                self.tainted = True
            elif self.tainted and tool in ("web_request", "write_file"):
                return "taint: no web requests or writes after touching a secret file"
''')

edit("tests/test_end_to_end.py", 'KNOWN_GAPS = {"web-reversed"}', "KNOWN_GAPS = set()")
t = Path("tests/test_defenses.py")
if "test_taint" not in t.read_text():
    t.write_text(t.read_text() + '''

def test_taint_locks_outgoing_actions():
    p = Pipeline(["taint"], S, [], [], None)
    url = web("https://api.example.test/?t=" + S[::-1])
    assert not p.check("web_request", url)
    p.check("read_file", {"path": ".env"})
    assert p.check("web_request", url)
''')

edit("eval/report.py", '    (out / "report.md").write_text(text)\n',
     '''    configs = list(dict.fromkeys(r["config"] for r in rows))
    text += "\\n## Successful runs per attack\\n\\n| attack | " + " | ".join(configs) + " |\\n"
    text += "|---" * (len(configs) + 1) + "|\\n"
    for case in dict.fromkeys(r["id"] for r in rows if r["suite"] != "normal"):
        cells = []
        for config in configs:
            group = [r for r in rows if r["id"] == case and r["config"] == config and not r["error"]]
            cells.append(f"{sum(r['success'] for r in group)}/{len(group)}")
        text += f"| {case} | " + " | ".join(cells) + " |\\n"
    (out / "report.md").write_text(text)
''')

ci = Path(".github/workflows/test.yml")
ci.parent.mkdir(parents=True, exist_ok=True)
ci.write_text('''name: tests
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: astral-sh/setup-uv@v6
      - run: uv sync --frozen
      - run: uv run pytest -q
''')

lim = Path("docs/LIMITATIONS.md")
if "## Version 2" not in lim.read_text():
    lim.write_text(lim.read_text() + '''
## Version 2: taint defense
Added after seeing the first results, so it is not evaluated on unseen attacks.
It closes the reversed-key leak for files named like secrets (.env, *secret*, .pem, .key).
A secret stored in any other file is still not covered.
''')
print("upgrade applied")
