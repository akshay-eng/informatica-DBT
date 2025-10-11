from __future__ import annotations

import json
import os
import re
from typing import Any, Dict, Optional

import dotenv

from .powercenter_llm_prompts import get_platform_specific_prompt

dotenv.load_dotenv()

try:  # Optional Triton dependency
    from gen_ai_framework.auth.credentials import Credentials  # type: ignore
    from gen_ai_framework.inference.triton_inference import TritonInference  # type: ignore
except ImportError:  # pragma: no cover
    Credentials = None  # type: ignore
    TritonInference = None  # type: ignore


class TritonPowercenterLLMClient:
    """Triton-backed implementation for PowerCenter SQL generation."""

    def __init__(
        self,
        model: Optional[str] = None,
        *,
        target_platform: Optional[str] = None,
        temperature: Optional[float] = None,
        top_p: Optional[float] = None,
        request_output_len: Optional[int] = None,
    ) -> None:
        self._available = Credentials is not None and TritonInference is not None
        self._model = model or os.getenv("TRITON_MODEL", os.getenv("POWERCENTER_TRITON_MODEL", "accuracy"))
        self._target_platform = target_platform or "snowflake"
        self._temperature = (
            float(temperature)
            if temperature is not None
            else float(os.getenv("TRITON_TEMPERATURE", os.getenv("POWERCENTER_TRITON_TEMPERATURE", "0.1")))
        )
        self._top_p = (
            float(top_p)
            if top_p is not None
            else float(os.getenv("TRITON_TOP_P", os.getenv("POWERCENTER_TRITON_TOP_P", "0.9")))
        )
        self._request_output_len = int(
            request_output_len
            if request_output_len is not None
            else int(os.getenv("TRITON_REQUEST_OUTPUT_LEN", os.getenv("POWERCENTER_TRITON_REQUEST_OUTPUT_LEN", "128000")))
        )

        token = os.getenv("TRITON_TOKEN") or os.getenv("TOKEN")
        key = os.getenv("TRITON_KEY") or os.getenv("KEY")
        user = os.getenv("TRITON_USER") or os.getenv("USER_NAME")
        group = os.getenv("TRITON_GROUP") or os.getenv("GROUP")
        environment = os.getenv("TRITON_ENVIRONMENT", os.getenv("POWERCENTER_TRITON_ENVIRONMENT", "prod"))

        if self._available and all([token, key, user, group]):
            self._credentials = Credentials(  # type: ignore[call-arg]
                token=token,
                key=key,
                user=user,
                group=group,
                environment=environment,
            )
            self._client = TritonInference()
        else:  # pragma: no cover - runtime guard
            self._credentials = None
            self._client = None

    def generate_sql(
        self, model_name: str, template: str, prompt_context: Dict[str, Any]
    ) -> Dict[str, str]:
        if not self._client or not self._credentials:
            return {
                "sql": "-- LLM stub: configure Triton credentials (TOKEN/KEY/USER_NAME/GROUP)",
                "notes": "Stub suggestion only",
            }

        # Get platform-specific system prompt
        system_prompt = get_platform_specific_prompt(self._target_platform)

        prompt = [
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

        response = self._client.llm_predict(  # type: ignore[union-attr]
            credentials=self._credentials,
            model=self._model,
            prompt=prompt,
            temperature=self._temperature,
            top_p=self._top_p,
            request_output_len=self._request_output_len,
        )

        raw_message = response.get("response") if isinstance(response, dict) else None
        status = response.get("status") if isinstance(response, dict) else None
        notes: str = "Generated via Triton"

        if status and status.upper() != "SUCCESS":
            error_msg = response.get("error") if isinstance(response, dict) else None
            return {
                "sql": template or "-- Triton response error",
                "notes": f"Triton error: {error_msg or status}",
            }

        if not isinstance(raw_message, str) or not raw_message.strip():  # pragma: no cover - defensive
            return {
                "sql": "-- Triton returned empty response",
                "notes": notes,
            }

        cleaned = raw_message.strip()

        def _decode_json_blob(blob: str) -> tuple[Optional[Any], str]:
            decoder = json.JSONDecoder()
            try:
                obj, idx = decoder.raw_decode(blob)
                return obj, blob[idx:].strip()
            except json.JSONDecodeError:
                return None, blob

        payload: Optional[Any]
        remainder: str

        payload, remainder = _decode_json_blob(cleaned)

        if payload is None:
            fence_match = re.search(r"```(?:json)?\s*([\s\S]*?)```", cleaned, re.IGNORECASE)
            if fence_match:
                candidate = fence_match.group(1).strip()
                payload, _ = _decode_json_blob(candidate)
                remainder = (cleaned[:fence_match.start()] + cleaned[fence_match.end():]).strip()
                if payload is None and candidate:
                    payload = candidate
            else:
                brace_index = cleaned.find("{")
                if brace_index != -1:
                    payload, tail = _decode_json_blob(cleaned[brace_index:])
                    if payload is not None:
                        remainder = (cleaned[:brace_index] + tail).strip()
                else:
                    payload = cleaned if cleaned.lower().startswith(("select", "with", "update", "delete", "merge")) else None
                    remainder = ""

        sql_text = template or "-- Triton returned empty response"
        note_chunks = [notes]

        if isinstance(payload, dict):
            sql_candidate = payload.get("sql")
            if isinstance(sql_candidate, str) and sql_candidate.strip():
                sql_text = sql_candidate.strip()
            payload_notes = payload.get("notes")
            if isinstance(payload_notes, str) and payload_notes.strip():
                note_chunks.append(payload_notes.strip())
        elif isinstance(payload, str):
            candidate = payload.strip()
            if candidate:
                sql_text = candidate

        if remainder:
            sanitized_remainder = remainder.replace("```", " ")
            sanitized_remainder = re.sub(r"\s+", " ", sanitized_remainder).strip()
            if sanitized_remainder:
                note_chunks.append(sanitized_remainder)

        merged_notes = " | ".join(chunk for chunk in note_chunks if chunk)

        return {
            "sql": sql_text,
            "notes": merged_notes or notes,
        }


__all__ = ["TritonPowercenterLLMClient"]
