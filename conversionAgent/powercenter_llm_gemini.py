from __future__ import annotations

import json
import os
from typing import Any, Dict, Optional

import dotenv

from .powercenter_llm_prompts import get_platform_specific_prompt

dotenv.load_dotenv()

try:  # Optional Google Generative AI dependency
    import google.generativeai as genai  # type: ignore
except ImportError:  # pragma: no cover
    genai = None  # type: ignore


class GeminiPowercenterLLMClient:
    """Google Gemini-backed implementation for PowerCenter SQL generation."""

    def __init__(self, model: Optional[str] = None, target_platform: Optional[str] = None) -> None:
        self._model_name = model or os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
        self._target_platform = target_platform or "snowflake"
        api_key = os.getenv("GEMINI_API_KEY")

        if api_key and genai is not None:
            genai.configure(api_key=api_key)
            self._model = genai.GenerativeModel(
                model_name=self._model_name,
                generation_config={
                    "temperature": 0.1,
                    "top_p": 0.95,
                    "top_k": 40,
                    "max_output_tokens": 8192,
                }
            )
        else:
            self._model = None

    def generate_sql(
        self, model_name: str, template: str, prompt_context: Dict[str, Any]
    ) -> Dict[str, str]:
        """Return a dict with `sql` and `notes` fields."""

        if self._model is None:
            return {
                "sql": "-- LLM stub: configure GEMINI_API_KEY for live suggestions",
                "notes": "Stub suggestion only",
            }

        # Get platform-specific system prompt
        system_prompt = get_platform_specific_prompt(self._target_platform)

        # Prepare the prompt combining system and user messages
        full_prompt = f"""{system_prompt}

Please process the following request and return a JSON response with 'sql' and 'notes' fields:

{json.dumps(
    {
        "model": model_name,
        "template": template,
        "context": prompt_context,
    },
    indent=2,
)}"""

        try:
            response = self._model.generate_content(full_prompt)

            # Extract the response text
            response_text = response.text if response and hasattr(response, 'text') else ""

            # Try to parse as JSON first
            try:
                # Sometimes Gemini wraps JSON in code blocks, so let's clean that
                cleaned_text = response_text.strip()
                if cleaned_text.startswith("```json"):
                    cleaned_text = cleaned_text[7:]  # Remove ```json
                if cleaned_text.startswith("```"):
                    cleaned_text = cleaned_text[3:]  # Remove ```
                if cleaned_text.endswith("```"):
                    cleaned_text = cleaned_text[:-3]  # Remove trailing ```
                cleaned_text = cleaned_text.strip()

                payload = json.loads(cleaned_text)
                return {
                    "sql": payload.get("sql", "-- empty response"),
                    "notes": payload.get("notes", "Generated via Google Gemini"),
                }
            except json.JSONDecodeError:
                # If not JSON, treat the entire response as SQL
                return {
                    "sql": response_text or "-- empty response",
                    "notes": "Generated via Google Gemini",
                }

        except Exception as e:  # pragma: no cover - defensive
            return {
                "sql": f"-- Error generating SQL: {str(e)}",
                "notes": f"Error: {str(e)}",
            }


__all__ = ["GeminiPowercenterLLMClient"]
