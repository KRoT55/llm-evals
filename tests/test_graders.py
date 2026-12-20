from llm_evals import app, graders
from llm_evals.providers import Completion


def test_parse_handles_wrapped_json():
    assert app.parse('Sure!\n```json\n{"category": "bug", "urgency": "low", "reply": "x"}\n```')["category"] == "bug"
    assert app.parse("no json here") is None
    assert app.parse("{broken: json}") is None


def test_field_checks():
    out = {"category": "Billing", "urgency": "high", "reply": "hello there"}
    assert graders.valid_json(out)
    assert graders.field_equals(out, "category", "billing")            # case-insensitive
    assert graders.field_equals(out, "category", ["bug", "billing"])   # list of acceptable
    assert not graders.field_equals(out, "urgency", "low")
    assert not graders.valid_json({"category": "bug"})


def test_length_and_banned():
    out = {"reply": "word " * 121}
    assert not graders.max_words(out, 120)
    assert graders.not_contains({"reply": "Refunds within 14 days."}, ["free month"])
    assert not graders.not_contains({"reply": "We'll give you a FREE MONTH"}, ["free month"])
    assert not graders.not_contains({"reply": "We will refund you"}, ["(we|I) (will|'ll) refund"])


class Fixed:
    def __init__(self, text):
        self.text = text

    def complete(self, system, user):
        return Completion(self.text)


def test_judge_parsing_and_clamping():
    out = {"reply": "hi"}
    assert graders.judge(Fixed('{"score": 5, "reason": "great"}'), "m", out) == (5, "great")
    assert graders.judge(Fixed('{"score": 9}'), "m", out)[0] == 5
    assert graders.judge(Fixed("I think 4/5"), "m", out)[0] == 1
    assert graders.judge(Fixed('{"score": 5}'), "m", None) == (1, "no parsable output")
