from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any, Dict, Optional

import dotenv

from .powercenter_llm_prompts import get_platform_specific_prompt

dotenv.load_dotenv()

try:  # Optional Triton dependency
    from gen_ai_framework.auth.credentials import Credentials  # type: ignore
    from gen_ai_framework.inference.triton_inference import TritonInference  # type: ignore
    from gen_ai_framework.processing.triton_embeddings import TritonEmbeddings  # type: ignore
    from gen_ai_framework.indexing.vector_tools import GenAIVectorDB  # type: ignore
except ImportError:  # pragma: no cover
    Credentials = None  # type: ignore
    TritonInference = None  # type: ignore
    TritonEmbeddings = None  # type: ignore
    GenAIVectorDB = None  # type: ignore


class TritonPowercenterRAGClient:
    """Triton-backed RAG implementation for PowerCenter SQL generation with context retrieval."""

    def __init__(
        self,
        model: Optional[str] = None,
        *,
        target_platform: Optional[str] = None,
        temperature: Optional[float] = None,
        top_p: Optional[float] = None,
        request_output_len: Optional[int] = None,
        vector_db_path: Optional[Path] = None,
        max_rag_chunks: int = 5,
    ) -> None:
        """
        Initialize the RAG-enabled PowerCenter LLM client.

        Args:
            model: Triton model name (default: "accuracy")
            target_platform: Target SQL platform (default: "snowflake")
            temperature: LLM temperature
            top_p: LLM top_p sampling parameter
            request_output_len: Max output token length
            vector_db_path: Path to persist vector database
            max_rag_chunks: Maximum number of context chunks to retrieve (default: 5)
        """
        self._available = (
            Credentials is not None
            and TritonInference is not None
            and TritonEmbeddings is not None
            and GenAIVectorDB is not None
        )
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
        self._max_rag_chunks = max_rag_chunks

        # Initialize credentials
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

            # Initialize embeddings and vector database
            self._embedder = TritonEmbeddings(credentials=self._credentials)

            # Set up vector database
            if vector_db_path is None:
                vector_db_path = Path(os.getenv("VECTOR_DB_PATH", "vectordb_powercenter"))

            self._vector_db = GenAIVectorDB(
                self._embedder.model,
                persist_path=vector_db_path
            )
        else:  # pragma: no cover - runtime guard
            self._credentials = None
            self._client = None
            self._embedder = None
            self._vector_db = None

    def add_knowledge_document(
        self,
        content: str | Path,
        source: str,
        file_type: Optional[str] = None,
    ) -> Optional[str]:
        """
        Add a knowledge document to the vector database for RAG retrieval.

        Args:
            content: File path or text content
            source: Document name/identifier
            file_type: File extension (e.g., ".pdf", ".txt", ".json")

        Returns:
            Document hash ID if successful, None otherwise
        """
        if not self._vector_db:
            return None

        try:
            # Infer file type if not provided
            if file_type is None and isinstance(content, Path):
                file_type = content.suffix

            doc_id = self._vector_db.add_document(
                content=content,
                source=source,
                file_type=file_type or ".txt"
            )
            return doc_id
        except Exception as e:
            print(f"Warning: Failed to add document to vector DB: {e}")
            return None

    def list_knowledge_documents(self) -> list[str]:
        """List all document IDs in the vector database."""
        if not self._vector_db:
            return []
        return self._vector_db.list_documents()

    def delete_knowledge_document(self, document_hash: str) -> bool:
        """
        Delete a document from the vector database.

        Args:
            document_hash: Document ID to delete

        Returns:
            True if successful, False otherwise
        """
        if not self._vector_db:
            return False

        try:
            self._vector_db.delete_document(document_hash=document_hash)
            return True
        except Exception:
            return False

    def _retrieve_context(
        self,
        query: str,
        document_hashes: Optional[list[str]] = None,
    ) -> str:
        """
        Retrieve relevant context from vector database.

        Args:
            query: Search query
            document_hashes: Optional list of specific document IDs to search

        Returns:
            Retrieved context as a string
        """
        if not self._vector_db:
            return ""

        try:
            # If no specific documents provided, search all documents
            if document_hashes is None:
                document_hashes = self.list_knowledge_documents()

            if not document_hashes:
                return ""

            context = self._vector_db.generate_context(
                document_hashes=document_hashes,
                prompt=query,
                max_num_chunks=self._max_rag_chunks
            )
            return context
        except Exception as e:
            print(f"Warning: Failed to retrieve RAG context: {e}")
            return ""

    def generate_sql(
        self,
        model_name: str,
        template: str,
        prompt_context: Dict[str, Any],
        *,
        use_rag: bool = True,
        document_hashes: Optional[list[str]] = None,
    ) -> Dict[str, str]:
        """
        Generate SQL with optional RAG context retrieval.

        Args:
            model_name: PowerCenter transformation model name
            template: Base SQL template
            prompt_context: Context dictionary for the transformation
            use_rag: Whether to use RAG retrieval (default: True)
            document_hashes: Optional specific documents to search

        Returns:
            Dictionary with 'sql' and 'notes' keys
        """
        if not self._client or not self._credentials:
            return {
                "sql": "-- LLM stub: configure Triton credentials (TOKEN/KEY/USER_NAME/GROUP)",
                "notes": "Stub suggestion only",
            }

        # Get platform-specific system prompt
        system_prompt = get_platform_specific_prompt(self._target_platform)

        # Build the user query for RAG retrieval
        query_text = f"""
PowerCenter Transformation: {model_name}
Template: {template}
Context: {json.dumps(prompt_context, indent=2)}
"""

        # Retrieve RAG context if enabled
        rag_context = ""
        if use_rag and self._vector_db:
            rag_context = self._retrieve_context(query_text, document_hashes)

        # Build the prompt with optional RAG context
        user_content = {
            "model": model_name,
            "template": template,
            "context": prompt_context,
        }

        if rag_context:
            user_content["knowledge_base_context"] = rag_context

        prompt = [
            {"role": "system", "content": system_prompt},
            {
                "role": "user",
                "content": json.dumps(user_content, indent=2),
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
        notes: str = f"Generated via Triton{'with RAG context' if rag_context else ''}"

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

        # Parse the response (same logic as original)
        cleaned = raw_message.strip()

        def _decode_json_blob(blob: str) -> tuple[Optional[Any], str]:
            decoder = json.JSONDecoder()
            try:
                obj, idx = decoder.raw_decode(blob)
                return obj, blob[idx:].strip()
            except json.JSONDecodeError:
                return None, blob

        import re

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


__all__ = ["TritonPowercenterRAGClient"]
