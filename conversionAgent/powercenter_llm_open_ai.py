from __future__ import annotations

import json
import os
from typing import Any, Dict, Optional

import dotenv

from .powercenter_llm_prompts import get_platform_specific_prompt

dotenv.load_dotenv()

try:  # Optional OpenAI dependency
    from openai import OpenAI  # type: ignore
except ImportError:  # pragma: no cover
    OpenAI = None  # type: ignore


class OpenAIPowercenterLLMClient:
    """OpenAI-backed implementation for PowerCenter SQL generation."""

    def __init__(self, model: Optional[str] = None, target_platform: Optional[str] = None) -> None:
        self._model = model or os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        self._target_platform = target_platform or "snowflake"
        api_key = os.getenv("OPENAI_API_KEY")
        if api_key and OpenAI is not None:
            self._client = OpenAI(api_key=api_key)
        else:
            self._client = None

    def generate_sql(
        self, model_name: str, template: str, prompt_context: Dict[str, Any]
    ) -> Dict[str, str]:
        """Return a dict with `sql` and `notes` fields."""

        if self._client is None:
            return {
                "sql": "-- LLM stub: configure OPENAI_API_KEY for live suggestions",
                "notes": "Stub suggestion only",
            }

        # Get platform-specific system prompt
        system_prompt = get_platform_specific_prompt(self._target_platform)

        messages = [
            {"role": "system", "content": system_prompt},
            {
                "role": "user",
                "content": json.dumps(
                    {
                        "model": model_name,
                        "template": template,
                        "context": prompt_context,
                    },
                    indent=2,
                ),
            },
        ]

        schema = {
            "type": "json_schema",
            "json_schema": {
                "name": "dbt_sql_response",
                "schema": {
                    "type": "object",
                    "properties": {
                        "sql": {"type": "string"},
                        "notes": {"type": "string"},
                    },
                    "required": ["sql"],
                    "additionalProperties": False,
                },
            },
        }

        response = self._client.chat.completions.create(
            model=self._model,
            messages=messages,
            temperature=0.1,
            response_format=schema,
        )

        try:
            payload = json.loads(response.choices[0].message.content)
        except Exception:  # pragma: no cover - defensive
            payload = {"sql": response.choices[0].message.content or "-- empty response"}

        return {
            "sql": payload.get("sql", "-- empty response"),
            "notes": payload.get("notes", "Generated via OpenAI"),
        }


__all__ = ["OpenAIPowercenterLLMClient"]
