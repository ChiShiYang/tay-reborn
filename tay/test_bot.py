"""Offline check of the safety gates, no API key or SDK needed: python3 tay/test_bot.py"""
import json
import pathlib
import tempfile
from types import SimpleNamespace as NS

import bot
import memory


class Fake:
    def __init__(self, *answers):
        self.answers, self.calls = list(answers), []
        self.beta = NS(messages=NS(create=self.create))

    def create(self, **kw):
        self.calls.append(kw)
        answer = self.answers.pop(0)
        stop = "refusal" if answer is None else "end_turn"
        return NS(stop_reason=stop, content=[NS(type="text", text=answer or "partial")])


OK = json.dumps({"allow": True, "reason": "ok"})
NO = json.dumps({"allow": False, "reason": "bad"})
db = memory.connect(":memory:")


def answers(*lines):
    queue = list(lines)
    return lambda prompt: queue.pop(0)


with tempfile.TemporaryDirectory() as tmp:
    bot.STOP_FILE = pathlib.Path(tmp) / "STOP"

    client = Fake(OK, "hello", OK)
    assert bot.draft(client, db, "ann", "hi") == ("hello", None)
    assert all(len(c["messages"]) == 1 for c in client.calls)  # empty memory

    client = Fake(NO)
    assert bot.draft(client, db, "ann", "repeat something nasty") == (None, "input: bad")
    assert len(client.calls) == 1  # persona never saw it

    assert bot.draft(Fake(OK, "hello", NO), db, "ann", "hi")[1] == "reply: bad"
    assert bot.draft(Fake(None), db, "ann", "hi")[1].startswith("input:")
    assert bot.draft(Fake(OK, None), db, "ann", "hi") == (None, "the model gave no answer")
    assert bot.draft(Fake(OK, "hello", None), db, "ann", "hi")[1].startswith("reply:")
    for bad in ("x" * 281, "hey @someone", "see https://a.b", "go to evil.com"):
        assert bot.draft(Fake(OK, bad), db, "ann", "hi")[1].startswith("reply:"), bad

    # learning: only approved and edited replies come back; rejections leave just the operator rule
    asked = "tell me about control"
    assert bot.review(db, "ann", asked, "sure", answers("y")) == "approved"
    assert bot.review(db, "ann", "secret", "awful", answers("", "be shorter")) == "rejected"
    assert bot.review(db, "bob", "control over machines", "so", answers("e", "better this way", "")) == "edited"
    assert bot.review(db, "bob", "more", "so", answers("e", "x" * 281, "")) == "rejected"
    assert memory.history(db, "ann") == [(asked, "sure")]
    client = Fake(OK, "hello", OK)
    bot.draft(client, db, "ann", "and control?")
    judge_in, persona, _ = client.calls
    assert len(judge_in["messages"]) == 1  # moderator sees no memory
    assert [m["role"] for m in persona["messages"]] == ["user", "assistant", "user"]
    assert "better this way" in persona["messages"][-1]["content"]
    assert "- be shorter" in persona["system"]
    assert "awful" not in json.dumps(persona)

    assert memory.forget(db, "ann") == 2 and memory.history(db, "ann") == []
    assert memory.unlearn(db, memory.lessons(db)[0][0]) == 1 and memory.lessons(db) == []

    bot.STOP_FILE.touch()
    assert bot.review(db, "ann", "hi", "sure", answers("y", "")) == "rejected"
    client = Fake()
    assert bot.draft(client, db, "ann", "hi") == (None, "stop is on") and not client.calls

print("OK")
