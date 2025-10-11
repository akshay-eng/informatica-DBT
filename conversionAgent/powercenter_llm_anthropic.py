from __future__ import annotations

import json
import os
from typing import Any, Dict, Optional

import dotenv

from .powercenter_llm_prompts import get_platform_specific_prompt

dotenv.load_dotenv()

try:  # Optional Anthropic dependency
    from anthropic import Anthropic  # type: ignore
except ImportError:  # pragma: no cover
    Anthropic = None  # type: ignore


class AnthropicPowercenterLLMClient:
    """Anthropic Claude-backed implementation for PowerCenter SQL generation."""

    def __init__(self, model: Optional[str] = None, target_platform: Optional[str] = None) -> None:
        self._model = model or os.getenv("ANTHROPIC_MODEL", "claude-3-5-haiku-20241022")
        self._target_platform = target_platform or "snowflake"
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if api_key and Anthropic is not None:
            self._client = Anthropic(api_key=api_key)
        else:
            self._client = None

    def generate_sql(
        self, model_name: str, template: str, prompt_context: Dict[str, Any]
    ) -> Dict[str, str]:
        """Return a dict with `sql` and `notes` fields."""

        if self._client is None:
            return {
                "sql": "-- LLM stub: configure ANTHROPIC_API_KEY for live suggestions",
                "notes": "Stub suggestion only",
            }

        # Prepare the user message with the context
        user_message = json.dumps(
            {
                "model": model_name,
                "template": template,
                "context": prompt_context,
            },
            indent=2,
        )

        # Get platform-specific system prompt
        system_prompt = get_platform_specific_prompt(self._target_platform)

        try:
            response = self._client.messages.create(
                model=self._model,
                max_tokens=4096,
                temperature=0.1,
                system=system_prompt,
                messages=[
                    {
                        "role": "user",
                        "content": user_message,
                    }
                ],
            )

            # Extract the response content
            response_text = response.content[0].text if response.content else ""

            # Try to parse as JSON first
            try:
                payload = json.loads(response_text)
                return {
                    "sql": payload.get("sql", "-- empty response"),
                    "notes": payload.get("notes", "Generated via Anthropic Claude"),
                }
            except json.JSONDecodeError:
                # If not JSON, treat the entire response as SQL
                return {
                    "sql": response_text or "-- empty response",
                    "notes": "Generated via Anthropic Claude",
                }

        except Exception as e:  # pragma: no cover - defensive
            return {
                "sql": f"-- Error generating SQL: {str(e)}",
                "notes": f"Error: {str(e)}",
            }


__all__ = ["AnthropicPowercenterLLMClient"]
