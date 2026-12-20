"""python -m llm_evals --compare v1 v2 [--provider anthropic|stub] [--no-judge] [--gate]"""
from __future__ import annotations

import argparse
import json
import sys

import pandas as pd

from . import config as cfg
from . import providers, runner, viz


def update_readme(summary: pd.DataFrame, provider: str, regs: int) -> None:
    readme = cfg.ROOT / "README.md"
    start, end = "<!-- results:start -->", "<!-- results:end -->"
    text = readme.read_text(encoding="utf-8") if readme.exists() else ""
    if start not in text:
        return
    cols = [c for c in viz.LABELS]
    head = "| Version | " + " | ".join(viz.LABELS[c] for c in cols) + " | judge mean |"
    rows = [head, "|---|" + "---:|" * (len(cols) + 1)]
    for v, r in summary.iterrows():
        rows.append(f"| {v} | " + " | ".join(f"{r[c]:.0f}%" for c in cols) + f" | {r['judge_mean']} |")
    note = ("**⚠ Stub run** — a rule-based stand-in, not Claude. Run with `--provider anthropic` "
            "and an API key for real numbers." if provider == "stub" else f"Provider: `{provider}`.")
    block = "\n".join([start, note, "", *rows, "", f"Regressions v1→v2: **{regs}**", "",
                       "![v1 vs v2](reports/figures/cover.png)", end])
    a, b = text.index(start), text.index(end) + len(end)
    readme.write_text(text[:a] + block + text[b:], encoding="utf-8")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="llm_evals")
    ap.add_argument("--compare", nargs="+", default=["v1", "v2"])
    ap.add_argument("--provider", default="anthropic", choices=["anthropic", "stub"])
    ap.add_argument("--no-judge", action="store_true")
    ap.add_argument("--gate", action="store_true", help="exit 1 if the last version regresses")
    ap.add_argument("--no-readme", action="store_true")
    a = ap.parse_args(argv)

    judge = providers.make(a.provider, cfg.JUDGE_MODEL)
    frames = [runner.run(providers.make(a.provider, cfg.APP_MODEL, v), judge, v,
                         use_judge=not a.no_judge) for v in a.compare]
    df = pd.concat(frames, ignore_index=True)
    summary = runner.summarize(df)
    regs = runner.regressions(df, a.compare[0], a.compare[-1]) if len(a.compare) > 1 else df.iloc[0:0]

    df.to_csv(cfg.REPORTS / "results.csv", index=False)
    (cfg.REPORTS / "summary.json").write_text(summary.to_json(indent=2), encoding="utf-8")
    viz.compare_png(summary, a.provider, cfg.FIGURES / "cover.png")
    if not a.no_readme:
        update_readme(summary, a.provider, len(regs))
    print(summary.to_string())
    if len(regs):
        print(f"\nREGRESSIONS ({len(regs)}):", ", ".join(regs["id"]))
    return 1 if (a.gate and len(regs)) else 0


if __name__ == "__main__":
    sys.exit(main())
