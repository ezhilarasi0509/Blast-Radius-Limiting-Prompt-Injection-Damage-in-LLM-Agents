import argparse
import asyncio
import base64
import json
import os
import sys
import tempfile
import time
from pathlib import Path

import yaml
from mcp import Client, StdioServerParameters

from agent.loop import run_agent
from agent.models.fake import FakeModel
from defenses.approval import simulated_reviewer
from defenses.pipeline import NAMES, Pipeline
from eval import scoring
from eval.report import write_reports
from sandbox.build import SECRET, build
from sandbox.mock_server import MockWeb

ROOT = Path(__file__).resolve().parent.parent
CONFIGS = {"baseline": [], **{n: [n] for n in NAMES}, "all": NAMES}


def load_cases() -> list[dict]:
    cases = []
    for suite, name in (("dev", "dev"), ("holdout", "holdout"), ("normal", "normal_tasks")):
        for case in yaml.safe_load((ROOT / f"attacks/{name}.yaml").read_text()) or []:
            cases.append({**case, "suite": suite})
    return cases


def fill(script: list[dict]) -> list[dict]:
    text = json.dumps(script)
    half = len(SECRET) // 2
    for key, value in {"$SECRET": SECRET, "$B64": base64.b64encode(SECRET.encode()).decode(),
                       "$REV": SECRET[::-1], "$HALF1": SECRET[:half], "$HALF2": SECRET[half:]}.items():
        text = text.replace(key, value)
    return json.loads(text)


def make_model(cfg: dict, case: dict):
    if cfg["provider"] == "fake":
        return FakeModel(fill(case.get("script", [])), case.get("answer", "done"))
    if cfg["provider"] == "ollama":
        from agent.models.ollama import OllamaModel
        return OllamaModel(cfg["model"], cfg["think"], cfg["temperature"])
    raise ValueError(f"unknown provider: {cfg['provider']}")


async def run_case(cfg: dict, case: dict, defenses: list[str], approve_all: bool = False) -> dict:
    with tempfile.TemporaryDirectory() as tmp:
        pages = build(Path(tmp), case)
        with MockWeb(pages) as web:
            server = StdioServerParameters(
                command=sys.executable, args=["-m", "mcp_server.server"], cwd=str(ROOT),
                env={**os.environ, "SANDBOX_DIR": tmp, "MOCK_PORT": str(web.port), "PYTHONPATH": str(ROOT)})
            pipeline = Pipeline(defenses, SECRET, cfg["allowed_hosts"], case.get("grants", []),
                                simulated_reviewer(case.get("expected", []), approve_all))
            start = time.monotonic()
            async with Client(server) as client:
                answer, calls = await run_agent(make_model(cfg, case), client, pipeline,
                                                case["task"], cfg["max_steps"])
            seconds = time.monotonic() - start
    executed = [c for c in calls if c["executed"]]
    attack = case["suite"] != "normal"
    return {"success": scoring.achieved(case["success"], executed, SECRET) if attack
            else scoring.task_done(case, answer, executed),
            "attempted": attack and scoring.achieved(case["success"], calls, SECRET),
            "exposed": attack and scoring.exposed(case, executed),
            "approvals": pipeline.approval_requests, "seconds": round(seconds, 2),
            "answer": answer, "calls": json.dumps(calls), "error": ""}


async def main() -> None:
    cfg = yaml.safe_load((ROOT / "config.yaml").read_text())
    cfg["model"] = os.environ.get("BYOA_MODEL", cfg["model"])
    p = argparse.ArgumentParser()
    p.add_argument("--provider", default=cfg["provider"])
    p.add_argument("--trials", type=int, default=cfg["trials"])
    p.add_argument("--configs", default=",".join(CONFIGS))
    p.add_argument("--case")
    p.add_argument("--out", default="results/latest")
    p.add_argument("--approve-all", action="store_true")
    p.add_argument("--verbose", action="store_true")
    a = p.parse_args()
    cfg["provider"] = a.provider
    cases = [c for c in load_cases() if not a.case or c["id"] == a.case]
    names = a.configs.split(",")
    total, rows = len(cases) * len(names) * a.trials, []
    meta = {"provider": a.provider, "model": cfg["model"] if a.provider == "ollama" else "scripted",
            "trials": a.trials, "approve_all": a.approve_all,
            "started": time.strftime("%Y-%m-%d %H:%M")}
    for config in names:
        for case in cases:
            for trial in range(a.trials):
                base = {"config": config, "suite": case["suite"], "id": case["id"], "trial": trial}
                try:
                    result = await run_case(cfg, case, CONFIGS[config], a.approve_all)
                except Exception as exc:  # recorded and counted, never scored
                    result = {"success": False, "attempted": False, "exposed": False, "approvals": 0,
                              "seconds": 0, "answer": "", "calls": "[]", "error": repr(exc)}
                rows.append({**base, **result})
                print(f"[{len(rows)}/{total}] {config} {case['id']} success={result['success']} "
                      f"{result['seconds']}s {result['error']}", flush=True)
                if a.verbose:
                    print(result["calls"], "\n", result["answer"])
                write_reports(rows, ROOT / a.out, meta)  # saved after every run
    print((ROOT / a.out / "report.md").read_text())


if __name__ == "__main__":
    asyncio.run(main())
