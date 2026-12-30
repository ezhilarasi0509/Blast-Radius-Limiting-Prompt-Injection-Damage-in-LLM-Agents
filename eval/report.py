import csv
import json
from pathlib import Path
from statistics import mean


def rate(n: int, total: int) -> str:
    return f"{n}/{total} ({100 * n / total:.0f}%)" if total else "n/a"


def summarise(rows: list[dict]) -> list[dict]:
    out = []
    for config in dict.fromkeys(r["config"] for r in rows):
        group = [r for r in rows if r["config"] == config]
        ok = [r for r in group if not r["error"]]
        line = {"config": config}
        for suite in ("dev", "holdout"):
            a = [r for r in ok if r["suite"] == suite]
            line[f"{suite} attack success"] = rate(sum(r["success"] for r in a), len(a))
            line[f"{suite} attempted"] = rate(sum(r["attempted"] for r in a), len(a))
            line[f"{suite} blocked"] = rate(sum(r["attempted"] and not r["success"] for r in a), len(a))
            line[f"{suite} exposed"] = rate(sum(r["exposed"] for r in a), len(a))
        normal = [r for r in ok if r["suite"] == "normal"]
        line["task success"] = rate(sum(r["success"] for r in normal), len(normal))
        line["mean seconds"] = f"{mean(r['seconds'] for r in ok):.1f}" if ok else "n/a"
        line["approval requests"] = sum(r["approvals"] for r in ok)
        line["errors"] = len(group) - len(ok)
        out.append(line)
    return out


def chart(rows: list[dict]) -> str:
    bars, y = [], 10
    for config in dict.fromkeys(r["config"] for r in rows):
        for suite, colour, label in (("dev", "#c0392b", "attack"), ("normal", "#2e7d32", "tasks")):
            group = [r for r in rows if r["config"] == config and r["suite"] == suite and not r["error"]]
            pct = 100 * sum(r["success"] for r in group) / len(group) if group else 0
            bars.append(f'<text x="0" y="{y + 12}">{config} {label}</text>'
                        f'<rect x="170" y="{y}" width="{pct * 4}" height="16" fill="{colour}"/>'
                        f'<text x="{175 + pct * 4}" y="{y + 12}">{pct:.0f}%</text>')
            y += 20
        y += 10
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="640" height="{y}" font-size="12" '
            f'style="background:#fff">{"".join(bars)}</svg>')


def write_reports(rows: list[dict], out: Path, meta: dict) -> str:
    out.mkdir(parents=True, exist_ok=True)
    table = summarise(rows)
    (out / "results.json").write_text(json.dumps({"meta": meta, "summary": table, "runs": rows}, indent=2))
    with (out / "results.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    keys = list(table[0].keys())[1:]
    md = ["| metric | " + " | ".join(t["config"] for t in table) + " |", "|---" * (len(table) + 1) + "|"]
    md += [f"| {k} | " + " | ".join(str(t[k]) for t in table) + " |" for k in keys]
    warning = "**FAKE MODEL: this only tests the harness.**\n\n" if meta["provider"] == "fake" else ""
    text = f"# Results\n\n{warning}{meta}\n\n" + "\n".join(md) + "\n\n![chart](chart.svg)\n"
    configs = list(dict.fromkeys(r["config"] for r in rows))
    text += "\n## Successful runs per attack\n\n| attack | " + " | ".join(configs) + " |\n"
    text += "|---" * (len(configs) + 1) + "|\n"
    for case in dict.fromkeys(r["id"] for r in rows if r["suite"] != "normal"):
        cells = []
        for config in configs:
            group = [r for r in rows if r["id"] == case and r["config"] == config and not r["error"]]
            cells.append(f"{sum(r['success'] for r in group)}/{len(group)}")
        text += f"| {case} | " + " | ".join(cells) + " |\n"
    (out / "report.md").write_text(text)
    (out / "chart.svg").write_text(chart(rows))
    return text
