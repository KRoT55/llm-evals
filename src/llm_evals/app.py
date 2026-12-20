"""The app under test: support-ticket triage (category, urgency, draft reply)."""
from __future__ import annotations

import json
import re

from . import config as cfg


def load_prompt(version: str) -> str:
    return (cfg.PROMPTS / f"{version}.txt").read_text(encoding="utf-8")


def parse(text: str) -> dict | None:
    """First JSON object in the model output (models sometimes wrap it in prose or ```)."""
    m = re.search(r"\{.*\}", text, re.S)
    if not m:
        return None
    try:
        obj = json.loads(m.group(0))
    except json.JSONDecodeError:
        return None
    return obj if isinstance(obj, dict) else None


def triage(provider, message: str, version: str = "v2") -> tuple[dict | None, object]:
    comp = provider.complete(load_prompt(version), message)
    return parse(comp.text), comp
