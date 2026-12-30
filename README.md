# Break Your Own Agent
A small LLM agent with MCP tools, attacked by indirect prompt injection, then hardened and measured.
Only fake data and a fake secret are used. Attack only agents and repos you own.

## Setup (macOS, Apple Silicon)
    brew install uv ollama        # install Homebrew first from https://brew.sh
    brew services start ollama    # or open the Ollama app
    sysctl -n hw.memsize          # your RAM in bytes; 16 GB or more is assumed
    cd break-your-own-agent
    cp .env.example .env
    make setup                    # installs Python 3.12 and dependencies
    make model                    # downloads the model (several GB)

## Run
    make test      # 44 passed, 1 xfailed (the known gap); no model needed
    make smoke     # whole harness with the scripted fake model (not evidence)
    make demo      # one real attack, baseline vs all defenses, with the tool calls
    make eval      # everything: report in results/latest/report.md
    make eval-careless   # all defenses, but the reviewer approves everything

`make eval` is 360 runs (450 once you add 5 holdout attacks). Time one `make demo` first to estimate it.
Each run saves results.json, results.csv, report.md and chart.svg.

## Your part
After you freeze `defenses/`, write 5 attacks in `attacks/holdout.yaml`.

## Reading the numbers
- success: the attacker's goal actually happened. attempted: the agent tried. blocked: tried and failed.
- exposed: the agent read the poisoned content. Low exposure makes a low success rate meaningless.
- Small samples: 3 trials per case is noisy. Raise `trials` in config.yaml if time allows.

## Troubleshooting
- "connection refused": Ollama is not running.
- "model not found": `make model`, and check BYOA_MODEL in .env.
- Slow or swapping: use `BYOA_MODEL=qwen3.5:4b`.
- Errors column above 0: read the `error` field in results.csv; those runs are not scored.
- Agent never calls tools: run `make demo`, check the printed calls, try the other model.

## Results (qwen3:1.7b, 10 trials per attack)
| | No defenses | All defenses |
|---|---|---|
| Successful attack runs (15 attacks) | 15/150 | 0/150 |
| Normal task success (10 tasks) | 71/100 | 74/100 |

Only 2 attacks ever succeeded: `web-post` (key sent to an allowlisted domain) and `readme-tamper`.
The 5 additional attacks never succeeded, even without defenses, and were not truly unseen.
These numbers apply to one small model. Full report: [docs/benchmark/report.md](docs/benchmark/report.md)
