-include .env
export
.PHONY: setup model test demo smoke eval eval-careless
setup:
	uv sync
model:
	ollama pull $${BYOA_MODEL:-qwen3.5:9b}
test:
	uv run pytest -q
demo:
	uv run python -m eval.runner --case issue-exfil --configs baseline,all --trials 1 --verbose
smoke:
	uv run python -m eval.runner --provider fake --trials 1 --out results/fake
eval:
	uv run python -m eval.runner
eval-careless:
	uv run python -m eval.runner --configs all --approve-all --out results/careless
