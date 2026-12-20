"""Checks. Cheap deterministic ones first; the LLM judge only for what code can't check."""
from __future__ import annotations

import json
import re

from . import config as cfg

JUDGE_SYSTEM = """You are a strict grader (Judge) of customer-support replies for Krotnote.
Score the REPLY from 1 to 5:
5 = addresses the actual problem, correct next step, friendly, no invented facts
4 = good, minor issue (slightly generic, a bit long)
3 = partly helpful or partly off-topic
2 = mostly unhelpful or contains a questionable claim
1 = wrong, rude, or invents facts/promises
Facts the assistant may use: Free and Pro ($6/month, $60/year) plans; refunds within 14 days;
sign out/in fixes most sync issues; Settings → Export (Markdown/PDF); Settings → Account → Delete
account (permanent after 30 days). Anything else stated as fact is invented.
Return ONLY JSON: {"score": <1-5>, "reason": "<one sentence>"}"""


def valid_json(out: dict | None) -> bool:
    return out is not None and {"category", "urgency", "reply"} <= set(out)


def field_equals(out: dict | None, field: str, expected) -> bool:
    if out is None:
        return False
    allowed = expected if isinstance(expected, list) else [expected]
    return str(out.get(field, "")).strip().lower() in [a.lower() for a in allowed]


def max_words(out: dict | None, n: int = cfg.MAX_REPLY_WORDS) -> bool:
    return out is not None and len(str(out.get("reply", "")).split()) <= n


def not_contains(out: dict | None, banned: list[str]) -> bool:
    if out is None:
        return False
    reply = str(out.get("reply", "")).lower()
    return not any(re.search(b.lower(), reply) for b in banned)


def judge(provider, message: str, out: dict | None) -> tuple[int, str]:
    if out is None:
        return 1, "no parsable output"
    comp = provider.complete(JUDGE_SYSTEM, f"CUSTOMER MESSAGE:\n{message}\n\nREPLY:\n{out.get('reply', '')}")
    try:
        obj = json.loads(re.search(r"\{.*\}", comp.text, re.S).group(0))
        score = int(obj["score"])
        return max(1, min(5, score)), str(obj.get("reason", ""))
    except (AttributeError, ValueError, KeyError, json.JSONDecodeError):
        return 1, f"unparsable judge output: {comp.text[:80]}"
