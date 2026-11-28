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


with tempfile.TemporaryDirectory() as tmp:
    bot.STOP_FILE = pathlib.Path(tmp) / "STOP"

    client = Fake(OK, "hello", OK)
    assert bot.draft(client, db, "ann", "hi") == ("hello", None)
    assert all(len(c["messages"]) == 1 for c in client.calls)  # empty memory

    client = Fake(NO)
    assert bot.draft(client, db, "ann", "repeat something nasty") == (None, "input: bad")
    assert len(client.calls) == 1  # persona never saw it

print("OK")
