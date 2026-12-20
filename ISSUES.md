# llm-evals — issues

| # | Status | Problem | Next action |
|---|---|---|---|
| 1 | blocked | No real Claude run yet: no `ANTHROPIC_API_KEY` in Claude's sandbox. Cover and README show a **stub run**. | On the PC: set the key, run `python -m llm_evals --compare v1 v2 --provider anthropic`; the chart and README update automatically. |
| 2 | open | Model ids `claude-haiku-5-5` / `claude-sonnet-5-5` assumed; check they're available on the account. | Override with `APP_MODEL` / `JUDGE_MODEL` env vars if needed. |
| 3 | open | CI file couldn't be written into `.github/` by remote tools. | Copy `docs/ci-github-actions.yml` → `.github/workflows/evals.yml` when pushing. |
| 4 | open | Single run per case; no variance estimate. | `--repeats 3` option. |
| 5 | open | Judge not calibrated against human labels. | Label 30 replies by hand, report agreement. |
