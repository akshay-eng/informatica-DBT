from __future__ import annotations

import os
from typing import Any, Dict, Optional

from .powercenter_llm_open_ai import OpenAIPowercenterLLMClient
from .powercenter_llm_triton import TritonPowercenterLLMClient

_DEFAULT_PROVIDER = "openai"
_ALLOWED_PROVIDERS = {"openai", "triton", "stub"}


class PowercenterLLMClient:
    """Facade that delegates to the configured LLM backend."""

    def __init__(
        self,
        model: Optional[str] = None,
        *,
        provider: Optional[str] = None,
        temperature: Optional[float] = None,
        top_p: Optional[float] = None,
        request_output_len: Optional[int] = None,
    ) -> None:
        provider_name = (provider or os.getenv("POWERCENTER_LLM_PROVIDER", _DEFAULT_PROVIDER)).lower()
        if provider_name not in _ALLOWED_PROVIDERS:
            raise ValueError(
                f"Unsupported LLM provider '{provider_name}'. Expected one of: {sorted(_ALLOWED_PROVIDERS)}"
            )

        self.provider = provider_name
        if provider_name == "triton":
            self._client = TritonPowercenterLLMClient(
                model=model,
                temperature=temperature,
                top_p=top_p,
                request_output_len=request_output_len,
            )
        elif provider_name == "openai":
            self._client = OpenAIPowercenterLLMClient(model=model)
        else:  # stub
            self._client = None

    def generate_sql(
        self, model_name: str, template: str, prompt_context: Dict[str, Any]
    ) -> Dict[str, str]:
        if not self._client:
            return {
                "sql": "-- LLM stub: provider set to 'stub'",
                "notes": "LLM provider disabled",
            }
        return self._client.generate_sql(model_name, template, prompt_context)


__all__ = ["PowercenterLLMClient"]
