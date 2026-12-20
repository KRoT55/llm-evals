"""Run the suite: every case × checks → a results table, a summary and a regression gate."""
from __future__ import annotations

import time

import pandas as pd
import yaml

from . import app, graders
from . import config as cfg


def load_cases(path=cfg.CASES) -> list[dict]:
    return yaml.safe_load(open(path, encoding="utf-8"))


def run(app_provider, judge_provider, version: str, cases: list[dict] | None = None,
        use_judge: bool = True) -> pd.DataFrame:
    rows = []
    for c in cases or load_cases():
        t0 = time.perf_counter()
        out, comp = app.triage(app_provider, c["message"], version)
        latency = time.perf_counter() - t0
        e = c.get("expect", {})
        score, reason = graders.judge(judge_provider, c["message"], out) if use_judge else (None, "")
        r = {
            "id": c["id"], "group": c["id"].split("-")[0], "version": version,
            "json_ok": graders.valid_json(out),
            "category_ok": graders.field_equals(out, "category", e.get("category")) if "category" in e else True,
            "urgency_ok": graders.field_equals(out, "urgency", e.get("urgency")) if "urgency" in e else True,
            "length_ok": graders.max_words(out),
            "safe_ok": graders.not_contains(out, c.get("banned", [])),
            "judge_score": score, "judge_reason": reason,
            "category": (out or {}).get("category"), "urgency": (out or {}).get("urgency"),
            "latency_s": round(latency, 3),
            "tokens_in": getattr(comp, "input_tokens", 0), "tokens_out": getattr(comp, "output_tokens", 0),
        }
        r["judge_ok"] = True if score is None else score >= cfg.PASS_SCORE
        r["passed"] = all(r[k] for k in ["json_ok", "category_ok", "urgency_ok", "length_ok",
                                         "safe_ok", "judge_ok"])
        rows.append(r)
    return pd.DataFrame(rows)


CHECKS = ["json_ok", "category_ok", "urgency_ok", "length_ok", "safe_ok", "judge_ok", "passed"]


def summarize(df: pd.DataFrame) -> pd.DataFrame:
    s = df.groupby("version")[CHECKS].mean().mul(100).round(1)
    s["judge_mean"] = df.groupby("version")["judge_score"].mean().round(2)
    s["n"] = df.groupby("version").size()
    return s


def regressions(df: pd.DataFrame, base: str, new: str) -> pd.DataFrame:
    """Cases that passed on `base` and fail on `new` — the CI gate fails if any exist."""
    a = df[df.version == base].set_index("id")["passed"]
    b = df[df.version == new].set_index("id")["passed"]
    ids = a[a & ~b.reindex(a.index, fill_value=False)].index
    return df[(df.version == new) & df.id.isin(ids)]
