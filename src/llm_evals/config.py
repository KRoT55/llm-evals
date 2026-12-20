import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROMPTS = Path(__file__).parent / "prompts"
CASES = ROOT / "evals" / "cases.yaml"
FIGURES = ROOT / "reports" / "figures"
REPORTS = ROOT / "reports"

APP_MODEL = os.environ.get("APP_MODEL", "claude-haiku-5-5")       # the app under test
JUDGE_MODEL = os.environ.get("JUDGE_MODEL", "claude-sonnet-5-5")  # stronger model grades replies
CATEGORIES = ["billing", "bug", "account", "feature_request", "how_to", "other"]
URGENCY = ["low", "medium", "high"]
PASS_SCORE = 4            # judge score (1–5) needed for the reply check to pass
MAX_REPLY_WORDS = 120

FIGURES.mkdir(parents=True, exist_ok=True)
