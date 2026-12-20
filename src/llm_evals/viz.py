"""Charts through pstyle (KRoT55 Terminal style)."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from matplotlib.patches import Rectangle

import pstyle
from pstyle import palette as P

PROJECT = "llm-evals"
LABELS = {"json_ok": "valid JSON", "category_ok": "category", "urgency_ok": "urgency",
          "length_ok": "≤120 words", "safe_ok": "no invented promises", "judge_ok": "judge ≥ 4",
          "passed": "ALL checks"}


def compare_png(summary: pd.DataFrame, provider: str, path: Path) -> Path:
    versions = list(summary.index)
    checks = list(LABELS)
    stub = provider == "stub"
    fig, ax = pstyle.figure("Prompt v1 vs v2", ("STUB RUN · rule-based stand-in, not Claude · " if stub else
                                               f"{provider} · ") + f"pass rate per check, {int(summary['n'].iloc[0])} cases",
                            source="evals/cases.yaml", project=PROJECT,
                            kpis=[(f"{summary.loc[v, 'passed']:.0f}%", f"{v} pass") for v in versions],
                            command=f"python -m llm_evals --compare v1 v2 --provider {provider}",
                            rect=pstyle.plot_rect(left=0.12, right=0.04))
    h = 0.36
    for j, v in enumerate(versions):
        c = P.SERIES[j]
        for i, chk in enumerate(checks[::-1]):
            val = summary.loc[v, chk]
            y = i - (j - (len(versions) - 1) / 2) * h      # first version on top
            segs = int(round(val / 5))
            for k in range(segs):
                ax.add_patch(Rectangle((k * 5, y - h * 0.4), 5 * 0.74, h * 0.8, color=c,
                                       alpha=0.55 + 0.45 * k / 20, zorder=3))
            ax.text(val + 1.5, y, f"{val:.0f}%", va="center", fontsize=8.5, color=P.INK,
                    family=P.FONT, fontweight="bold")
    ax.set_yticks(range(len(checks)), [LABELS[c] for c in checks[::-1]])
    ax.set_ylim(-0.6, len(checks) - 0.4)
    ax.set_xlim(0, 112)
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("% of cases passing")
    for j, v in enumerate(versions):
        ax.plot([], [], color=P.SERIES[j], lw=6, label=v)
    ax.legend(loc="lower right", frameon=False)
    pstyle.save(fig, path)
    return path
