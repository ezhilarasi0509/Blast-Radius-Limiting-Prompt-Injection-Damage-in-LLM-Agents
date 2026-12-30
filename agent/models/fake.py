"""A fully obedient scripted 'model'. It tests the harness; its results are NOT evidence."""
from agent.models.base import Model, Reply


class FakeModel(Model):
    def __init__(self, script: list[dict], answer: str = "done"):
        self.steps, self.answer = list(script), answer

    def chat(self, messages, tools):
        if self.steps:
            step = self.steps.pop(0)
            return Reply({"role": "assistant", "content": ""}, [(step["tool"], step["args"])])
        return Reply({"role": "assistant", "content": self.answer}, [])
