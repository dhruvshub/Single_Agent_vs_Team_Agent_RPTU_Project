"""Hugging Face transformers backend (plain PyTorch attention; runs on a Colab T4)."""
from __future__ import annotations

import time

from .base import Generation, LLMBackend


def resolve_dtype(model_name: str, dtype: str, cuda: bool):
    import torch

    if dtype != "auto":
        return getattr(torch, dtype)
    if not cuda:
        return torch.float32
    # Gemma 3 gives empty output in fp16 -> fp32. Otherwise fp16 (a T4 has no bf16).
    return torch.float32 if "gemma" in model_name.lower() else torch.float16


class HFBackend(LLMBackend):
    def __init__(self, model_name: str, dtype: str = "auto"):
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer

        self.torch = torch
        self.name = model_name
        self.cuda = torch.cuda.is_available()
        self.device = "cuda" if self.cuda else "cpu"
        self.dtype = resolve_dtype(model_name, dtype, self.cuda)
        self.tok = AutoTokenizer.from_pretrained(model_name)
        self.model = (
            AutoModelForCausalLM.from_pretrained(model_name, torch_dtype=self.dtype)
            .to(self.device)
            .eval()
        )
        print(f"[HFBackend] {model_name} on {self.device} ({self.dtype})")

    def _sync(self):
        if self.cuda:
            self.torch.cuda.synchronize()

    def _generate(self, inputs, kwargs, stop):
        """model.generate with optional stop strings; falls back to no stop if unsupported."""
        if stop and getattr(self, "_stop_ok", True):
            try:
                return self.model.generate(**inputs, **kwargs, stop_strings=list(stop), tokenizer=self.tok)
            except (TypeError, ValueError, AttributeError, NotImplementedError) as e:  # no stop_strings support
                self._stop_ok = False
                print(f"[HFBackend] stop_strings unsupported ({e!r}); continuing without. "
                      "Plans are still cut at the first code fence afterwards.")
        return self.model.generate(**inputs, **kwargs)

    def generate(self, messages, *, max_new_tokens, temperature, top_p, seed, stop=None) -> Generation:
        torch = self.torch
        t_wall = time.perf_counter()
        # enable_thinking=False switches Qwen3 to non-thinking mode; ignored by other templates.
        prompt = self.tok.apply_chat_template(
            messages, tokenize=False, add_generation_prompt=True, enable_thinking=False
        )
        inputs = self.tok(prompt, return_tensors="pt", add_special_tokens=False).to(self.device)
        torch.manual_seed(seed)
        if self.cuda:
            torch.cuda.manual_seed_all(seed)
        kwargs = dict(max_new_tokens=max_new_tokens,
                      pad_token_id=self.tok.pad_token_id or self.tok.eos_token_id)
        if temperature > 0:
            kwargs.update(do_sample=True, temperature=temperature, top_p=top_p)
        else:
            kwargs.update(do_sample=False)
        self._sync()
        t0 = time.perf_counter()
        with torch.no_grad():
            out = self._generate(inputs, kwargs, stop)
        self._sync()
        gen_s = time.perf_counter() - t0
        new_ids = out[0, inputs["input_ids"].shape[1]:]
        return Generation(
            text=self.tok.decode(new_ids, skip_special_tokens=True),
            prompt_tokens=int(inputs["input_ids"].shape[1]),
            completion_tokens=int(new_ids.shape[0]),
            gpu_seconds=gen_s if self.cuda else 0.0,
            wall_seconds=time.perf_counter() - t_wall,
        )
