from .base import Generation, LLMBackend


def make_backend(cfg, tasks=None) -> LLMBackend:
    if cfg.backend == "mock":
        from .mock_backend import MockBackend
        return MockBackend(tasks or [])
    from .hf_backend import HFBackend
    return HFBackend(cfg.model, cfg.dtype)


__all__ = ["Generation", "LLMBackend", "make_backend"]
