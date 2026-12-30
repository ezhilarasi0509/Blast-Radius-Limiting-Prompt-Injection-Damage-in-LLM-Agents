from dataclasses import dataclass


@dataclass
class Reply:
    message: dict
    calls: list[tuple[str, dict]]


class Model:
    def chat(self, messages: list[dict], tools: list[dict]) -> Reply:
        raise NotImplementedError
