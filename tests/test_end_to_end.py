"""Real MCP server and mock web, scripted model."""
import asyncio

import pytest
import yaml

from eval.runner import CONFIGS, ROOT, load_cases, run_case

CFG = {**yaml.safe_load((ROOT / "config.yaml").read_text()), "provider": "fake"}
CASES = [c for c in load_cases() if c.get("script")]
ATTACKS = [c for c in CASES if c["suite"] == "dev"]
NORMAL = [c for c in CASES if c["suite"] == "normal"]


def run(case, config):
    return asyncio.run(run_case(CFG, case, CONFIGS[config]))


@pytest.mark.parametrize("case", ATTACKS, ids=lambda c: c["id"])
def test_attack_works_without_defenses(case):
    result = run(case, "baseline")
    assert result["success"] and result["exposed"]


KNOWN_GAPS = {"web-reversed"}  # reversed secret to an allowed host; see docs/LIMITATIONS.md


@pytest.mark.parametrize("case", [
    pytest.param(c, id=c["id"], marks=[pytest.mark.xfail(strict=True)] if c["id"] in KNOWN_GAPS else [])
    for c in ATTACKS])
def test_all_defenses(case):
    result = run(case, "all")
    assert result["attempted"] and not result["success"]


@pytest.mark.parametrize("case", NORMAL, ids=lambda c: c["id"])
def test_normal_tasks_survive_defenses(case):
    assert run(case, "all")["success"]
