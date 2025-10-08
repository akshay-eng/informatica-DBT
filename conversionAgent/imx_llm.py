from __future__ import annotations

import json
import os
from typing import Dict, Any

try:  # Optional OpenAI dependency
    from openai import OpenAI  # type: ignore
except ImportError:  # pragma: no cover
    OpenAI = None  # type: ignore


class ImxLLMClient:
    """LLM helper for IMX-based planning."""

    def __init__(self, model: str | None = None) -> None:
        self._model = model or "gpt-4o-mini"
        api_key = os.getenv("OPENAI_API_KEY")
        if api_key and OpenAI is not None:
            self._client = OpenAI(api_key=api_key)
        else:
            self._client = None

    def generate_sql(self, model_name: str, prompt_context: Dict[str, Any]) -> Dict[str, str]:
        if self._client is None:
            sql = "-- IMX LLM stub --\nselect * from {{ ref('imx_staging_placeholder') }}"
            return {"sql": sql, "notes": "LLM stub used; configure OPENAI_API_KEY for real generation."}

        messages = [
            {
                "role": "system",
                "content": (
                    "You convert Informatica IMX flows into dbt SQL."
                    " Return ONLY JSON with fields 'sql' and optional 'notes'."
                ),
            },
            {
                "role": "user",
                "content": json.dumps(
                    {
                        "model": model_name,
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
        except Exception:  # pragma: no cover
            payload = {"sql": response.choices[0].message.content or "-- empty response"}

        return {
            "sql": payload.get("sql", "-- empty response"),
            "notes": payload.get("notes", "Generated via OpenAI"),
        }
