"""
Wrapper to seamlessly integrate RAG with the existing PowerCenter LLM client.
This allows the server to use RAG without major code changes.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any, Dict, Optional

from .powercenter_triton_rag import TritonPowercenterRAGClient


class PowercenterLLMRAGWrapper:
    """
    Wrapper that auto-initializes RAG and provides the same interface as PowercenterLLMClient.

    This allows easy integration with existing server code by providing a drop-in replacement
    that automatically loads the knowledge base and enables RAG.
    """

    def __init__(
        self,
        model: Optional[str] = None,
        *,
        provider: Optional[str] = None,
        target_platform: Optional[str] = None,
        temperature: Optional[float] = None,
        top_p: Optional[float] = None,
        request_output_len: Optional[int] = None,
        auto_load_knowledge: bool = True,
    ) -> None:
        """
        Initialize RAG wrapper.

        Args:
            model: LLM model identifier
            provider: LLM provider (should be "triton" for RAG)
            target_platform: Target SQL platform (snowflake, bigquery, spark)
            temperature: LLM temperature
            top_p: Top-p sampling parameter
            request_output_len: Maximum output tokens
            auto_load_knowledge: Automatically load knowledge base (default: True)
        """
        # Get RAG configuration from environment
        max_rag_chunks = int(os.getenv("MAX_RAG_CHUNKS", "5"))
        vector_db_path = Path(os.getenv("VECTOR_DB_PATH", "vectordb_powercenter"))

        # Initialize RAG client
        self.client = TritonPowercenterRAGClient(
            model=model,
            target_platform=target_platform or "snowflake",
            temperature=temperature,
            top_p=top_p,
            request_output_len=request_output_len,
            vector_db_path=vector_db_path,
            max_rag_chunks=max_rag_chunks,
        )

        self.knowledge_loaded = False

        # Auto-load knowledge base if requested
        if auto_load_knowledge:
            self._load_knowledge_base()

    def _load_knowledge_base(self) -> None:
        """Load the PowerCenter knowledge base into the vector database."""
        # Get knowledge base path from environment or use default
        kb_path_str = os.getenv(
            "RAG_KNOWLEDGE_BASE_PATH",
            "rag_kb/PowerCenter_RAG_Knowledge_Base.md"
        )
        kb_path = Path(kb_path_str)

        if not kb_path.exists():
            print(f"⚠ Warning: Knowledge base not found at {kb_path}")
            print(f"  Run: python3 generate_rag_markdown.py")
            print(f"  RAG will work but without project-specific context")
            return

        try:
            # Check if already loaded
            existing_docs = self.client.list_knowledge_documents()
            if existing_docs:
                print(f"✓ Using existing vector database with {len(existing_docs)} document(s)")
                self.knowledge_loaded = True
                return

            # Add knowledge base
            doc_id = self.client.add_knowledge_document(
                content=kb_path,
                source="PowerCenter Knowledge Base",
                file_type=kb_path.suffix,
            )

            if doc_id:
                file_size_kb = kb_path.stat().st_size / 1024
                print(f"✓ RAG enabled with knowledge base: {kb_path}")
                print(f"  Document ID: {doc_id}")
                print(f"  Size: {file_size_kb:.1f} KB")
                self.knowledge_loaded = True
            else:
                print(f"⚠ Warning: Failed to load knowledge base")

        except Exception as e:
            print(f"⚠ Warning: Error loading knowledge base: {e}")
            print(f"  RAG will work but without project-specific context")

    def add_knowledge_document(
        self,
        content: str | Path,
        source: str,
        file_type: Optional[str] = None,
    ) -> Optional[str]:
        """
        Add additional knowledge documents to the RAG system.

        Args:
            content: File path or text content
            source: Document identifier
            file_type: File extension (e.g., ".pdf", ".md")

        Returns:
            Document hash ID if successful, None otherwise
        """
        return self.client.add_knowledge_document(content, source, file_type)

    def list_knowledge_documents(self) -> list[str]:
        """List all document IDs in the knowledge base."""
        return self.client.list_knowledge_documents()

    def generate_sql(
        self,
        model_name: str,
        template: str,
        prompt_context: Dict[str, Any],
    ) -> Dict[str, str]:
        """
        Generate SQL using RAG.

        This method provides the same interface as PowercenterLLMClient.generate_sql()
        but automatically uses RAG for enhanced context.

        Args:
            model_name: PowerCenter transformation type (e.g., "Aggregator", "Lookup")
            template: Base SQL template
            prompt_context: Context dictionary with transformation details

        Returns:
            Dictionary with 'sql' and 'notes' keys
        """
        # Always use RAG for generation
        use_rag = os.getenv("USE_RAG", "true").lower() == "true"

        return self.client.generate_sql(
            model_name=model_name,
            template=template,
            prompt_context=prompt_context,
            use_rag=use_rag,
        )


# Convenience function for server integration
def create_rag_client(
    model: Optional[str] = None,
    provider: Optional[str] = None,
    target_platform: Optional[str] = None,
) -> PowercenterLLMRAGWrapper:
    """
    Create a RAG-enabled client with sensible defaults.

    This is a convenience function for easy server integration.

    Args:
        model: LLM model identifier
        provider: LLM provider (should be "triton")
        target_platform: Target SQL platform

    Returns:
        PowercenterLLMRAGWrapper instance
    """
    return PowercenterLLMRAGWrapper(
        model=model,
        provider=provider,
        target_platform=target_platform,
        auto_load_knowledge=True,
    )


__all__ = ["PowercenterLLMRAGWrapper", "create_rag_client"]
