"""Backend interface: every setup talks to the model only through this."""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class Generation:
    text: str
    prompt_tokens: int
    completion_tokens: int
    gpu_seconds: float    # synchronized time inside model.generate (0.0 on CPU / mock)
    wall_seconds: float   # wall-clock time of the call


class LLMBackend(ABC):
    name: str = "backend"

    @abstractmethod
    def generate(self, messages: list[dict], *, max_new_tokens: int,
                 temperature: float, top_p: float, seed: int,
                 stop: list[str] | None = None) -> Generation:
        """messages: [{'role': 'system'|'user'|'assistant', 'content': str}, ...]
        stop: optional stop strings; generation ends once one has been produced
        (the stop string itself may still appear at the end of the text)."""
