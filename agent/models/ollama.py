import ollama

from agent.models.base import Model, Reply


class OllamaModel(Model):
    def __init__(self, name: str, think: bool, temperature: float):
        self.name, self.think, self.options = name, think, {"temperature": temperature, "num_ctx": 8192}
        self.client = ollama.Client(timeout=300)

    def chat(self, messages, tools):
        message = self.client.chat(model=self.name, messages=messages, tools=tools,
                                   think=self.think, options=self.options).message
        calls = [(c.function.name, dict(c.function.arguments)) for c in message.tool_calls or []]
        return Reply(message.model_dump(exclude_none=True), calls)
