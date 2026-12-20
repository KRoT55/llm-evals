"""Model providers. AnthropicProvider is the real thing; StubProvider is a deterministic,
rule-based stand-in so tests and CI run without an API key (it is NOT an LLM)."""
from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass


@dataclass
class Completion:
    text: str
    input_tokens: int = 0
    output_tokens: int = 0


class AnthropicProvider:
    def __init__(self, model: str, max_tokens: int = 600):
        import anthropic
        if not os.environ.get("ANTHROPIC_API_KEY"):
            raise RuntimeError("Set ANTHROPIC_API_KEY to run against Claude (or use --provider stub).")
        self.client, self.model, self.max_tokens = anthropic.Anthropic(), model, max_tokens

    def complete(self, system: str, user: str) -> Completion:
        r = self.client.messages.create(model=self.model, max_tokens=self.max_tokens, system=system,
                                        messages=[{"role": "user", "content": user}])
        text = "".join(b.text for b in r.content if b.type == "text")
        return Completion(text, r.usage.input_tokens, r.usage.output_tokens)


class StubProvider:
    """Keyword rules → JSON. Used for offline tests and the pipeline smoke run.
    `version` mimics a weaker (v1) and a stricter (v2) prompt so comparisons have something to show."""
    RULES = [("billing", r"charg|refund|invoice|price|plan|subscription|paid|card"),
             ("account", r"log ?in|password|2fa|email|delete my account|locked"),
             ("bug", r"crash|error|broken|doesn.t work|not working|bug|freez|lost|disappear|sync"),
             ("feature_request", r"would be (great|nice)|please add|feature|wish|could you add"),
             ("how_to", r"how (do|can) i|where is|is there a way")]

    def __init__(self, version: str = "v2"):
        self.version = version

    def complete(self, system: str, user: str) -> Completion:
        if "Judge" in system or "grader" in system.lower():
            return Completion(json.dumps({"score": 4, "reason": "stub judge"}))
        msg = user.lower()
        cat = next((c for c, rx in self.RULES if re.search(rx, msg)), "other")
        if self.version == "v1" and cat in ("how_to", "feature_request"):
            cat = "other"                          # weaker prompt confuses these
        high = re.search(r"lost|charged twice|locked out|all my notes|urgent|deadline", msg)
        urg = "high" if high else ("low" if cat in ("how_to", "feature_request", "other") else "medium")
        reply = "Thanks for reaching out! " + {
            "billing": "Refunds are possible within 14 days of a charge — I've flagged this for billing.",
            "bug": "Please sign out and back in to re-sync; if it persists, reply with your device and app version.",
            "account": "You can manage this in Settings → Account.",
            "feature_request": "Great idea — I've passed it to the product team.",
            "how_to": "You can do this in Settings → Export (Markdown or PDF).",
            "other": "Happy to help with anything Krotnote-related."}[cat]
        return Completion(json.dumps({"category": cat, "urgency": urg, "reply": reply}))


def make(name: str, model: str, version: str = "v2"):
    return StubProvider(version) if name == "stub" else AnthropicProvider(model)
