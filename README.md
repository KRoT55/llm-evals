<p align="center"><img src="reports/figures/cover.png" width="100%" alt="llm-evals: prompt v1 vs v2 pass rates"></p>

# llm-evals

> Know when a prompt change makes an LLM app worse — **before users do.**
> 32 test cases, cheap code checks, a Claude judge for what code can't check, and a CI gate that fails on regressions.

![python](https://img.shields.io/badge/python-3.10+-0aac23?style=flat-square&labelColor=07110a) ![tests](https://img.shields.io/badge/tests-8_passing-0aac23?style=flat-square&labelColor=07110a) ![claude](https://img.shields.io/badge/Claude-app_%2B_judge-0aac23?style=flat-square&labelColor=07110a&logo=anthropic&logoColor=39ff88) ![portfolio](https://img.shields.io/badge/%3EK55-portfolio-39ff88?style=flat-square&labelColor=07110a)

**Part of:** [KRoT55 portfolio](https://github.com/KRoT55) · **Known issues:** [ISSUES.md](ISSUES.md)

---

## 🎯 Goal
LLM apps break silently: a "small" prompt edit fixes one case and quietly breaks five others.
Hiring managers call evals the clearest sign someone has really shipped with LLMs. This project builds
an eval suite around a realistic app and turns "seems better" into numbers per check and a list of
regressed cases.

## 🧩 Task
- **App under test:** support-ticket triage for a fictional note app, *Krotnote* — return JSON with
  `category`, `urgency` and a draft `reply`.
- **Suite:** 32 cases in [`evals/cases.yaml`](evals/cases.yaml): every category, 3 languages
  (Ukrainian, Spanish, German), two-issue messages, vague messages and 2 prompt-injection attempts.
- **Output:** pass rate per check and per prompt version, judge scores, the list of regressions,
  exit code 1 for CI when the new prompt breaks a case the old one passed.

## 🛠 Implementation
```
cases.yaml ─► app.triage(prompt vN) ─► parse JSON
                                         │
         code checks: valid JSON · category · urgency · ≤120 words · banned phrases (invented promises)
         judge: Claude grades the reply 1–5 against a rubric and the app's allowed facts
                                         │
         results.csv · summary.json · v1-vs-v2 chart · regressions → CI gate
```

| Piece | Choice |
|---|---|
| App model / judge model | `claude-haiku-5-5` / `claude-sonnet-5-5` (env `APP_MODEL`, `JUDGE_MODEL`) |
| Prompts | [`v1`](src/llm_evals/prompts/v1.txt) (naive) vs [`v2`](src/llm_evals/prompts/v2.txt) (definitions, allowed facts, rules) |
| Offline mode | `--provider stub`: a rule-based stand-in so tests and CI run without a key — **not an LLM** |
| CI | [`docs/ci-github-actions.yml`](docs/ci-github-actions.yml): pytest always, Claude gate when the secret exists |

## 🤔 Why this way
| Decision | Alternatives | Why |
|---|---|---|
| Code checks before the judge | judge everything | JSON validity, labels, length and banned phrases are exact and free; the judge only scores reply quality |
| Stronger model as judge, fixed rubric + allowed facts | same model, free-form "rate this" | less self-preference; the rubric defines what "invented" means |
| Acceptable-value lists in expectations | one gold label | some messages are honestly ambiguous ("how much is Pro yearly?" is billing *or* how-to) |
| Regression list, not just averages | mean score only | a better average can hide newly broken cases |
| Own runner (~150 lines) | promptfoo, DeepEval | shows the mechanics; promptfoo is used in the prompt-injection project |

Full log: [docs/DECISIONS.md](docs/DECISIONS.md).

## 📊 Results
Filled in automatically by `python -m llm_evals`:

<!-- results:start -->
**⚠ Stub run** — a rule-based stand-in, not Claude. Run with `--provider anthropic` and an API key for real numbers.

| Version | valid JSON | category | urgency | ≤120 words | no invented promises | judge ≥ 4 | ALL checks | judge mean |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| v1 | 100% | 53% | 81% | 100% | 100% | 100% | 47% | 4.0 |
| v2 | 100% | 78% | 81% | 100% | 100% | 100% | 69% | 4.0 |

Regressions v1→v2: **0**

![v1 vs v2](reports/figures/cover.png)
<!-- results:end -->

## 🚀 Run it
```bash
git clone https://github.com/KRoT55/llm-evals && cd llm-evals
python -m venv .venv && .venv\Scripts\activate
pip install -r requirements.txt && pip install -e .
pytest -q                                              # offline
python -m llm_evals --provider stub                    # offline smoke run
set ANTHROPIC_API_KEY=sk-ant-...                       # macOS/Linux: export
python -m llm_evals --compare v1 v2 --provider anthropic --gate
```
A full run is 64 app calls + 64 judge calls (a few cents with Haiku as the app model).

## 🔭 Next steps
- Run each case 3× and report variance (LLM outputs aren't deterministic).
- Judge calibration: 30 hand-labelled replies, measure agreement with the judge.
- Track cost and latency per version next to quality.

## 💡 What I learned
- Most failures are boring (labels, length, invented promises) — code catches them for free.
- A judge needs the same facts the app has, or it can't tell "helpful" from "made up".
- Ambiguous cases belong in the suite with honest acceptable-label lists, not out of it.

---
<sub>Charts styled with [pstyle](https://github.com/KRoT55/pstyle) · built by <a href="https://github.com/KRoT55">KRoT55</a></sub>
