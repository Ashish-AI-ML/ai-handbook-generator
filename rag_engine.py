"""LightRAG engine — wraps LightRAG with Grok 4.1 as the LLM backend."""

import os
import asyncio
import shutil
from pathlib import Path
from functools import partial

from lightrag import LightRAG, QueryParam
from lightrag.llm.openai import openai_complete_if_cache, openai_embed
from lightrag.utils import EmbeddingFunc

import config


class RAGEngine:
    """Manages a LightRAG instance per document."""

    def __init__(self, doc_id: str | None = None):
        self.doc_id = doc_id or "default"
        self.working_dir = os.path.join(config.LIGHTRAG_DATA_DIR, self.doc_id)
        os.makedirs(self.working_dir, exist_ok=True)
        self.rag: LightRAG | None = None

    # ── LLM function (Grok 4.1 via OpenAI-compatible API) ────
    @staticmethod
    async def _llm_func(
        prompt: str,
        system_prompt: str | None = None,
        history_messages: list | None = None,
        keyword_extraction: bool = False,
        **kwargs,
    ) -> str:
        history_messages = history_messages or []
        return await openai_complete_if_cache(
            model=config.LLM_MODEL,
            prompt=prompt,
            system_prompt=system_prompt,
            history_messages=history_messages,
            api_key=config.XAI_API_KEY,
            base_url=config.XAI_BASE_URL,
            **kwargs,
        )

    # ── Embedding function ────────────────────────────────────
    @staticmethod
    def _build_embedding_func() -> EmbeddingFunc:
        return EmbeddingFunc(
            embedding_dim=config.EMBEDDING_DIM,
            max_token_size=config.EMBEDDING_MAX_TOKENS,
            func=partial(
                openai_embed,
                model=config.EMBEDDING_MODEL,
                api_key=config.EMBEDDING_API_KEY,
                base_url=config.EMBEDDING_BASE_URL,
            ),
        )

    # ── Lifecycle ─────────────────────────────────────────────
    async def initialize(self) -> "RAGEngine":
        """Create and initialise the LightRAG instance."""
        self.rag = LightRAG(
            working_dir=self.working_dir,
            llm_model_func=self._llm_func,
            embedding_func=self._build_embedding_func(),
        )
        await self.rag.initialize_storages()
        return self

    async def close(self):
        """Cleanly shut down storages."""
        if self.rag:
            await self.rag.finalize_storages()

    # ── Document indexing ─────────────────────────────────────
    async def index_document(self, text: str) -> None:
        """Insert document text into the LightRAG knowledge graph + vector index."""
        if not self.rag:
            raise RuntimeError("RAGEngine not initialised — call .initialize() first")
        await self.rag.ainsert(text)

    # ── Querying ──────────────────────────────────────────────
    async def query(self, question: str, mode: str = "hybrid") -> str:
        """
        Query the indexed documents.

        Args:
            question: The user's question.
            mode: One of 'naive', 'local', 'global', 'hybrid'.

        Returns:
            The LLM-generated answer grounded in the indexed documents.
        """
        if not self.rag:
            raise RuntimeError("RAGEngine not initialised — call .initialize() first")
        result = await self.rag.aquery(
            question,
            param=QueryParam(mode=mode),
        )
        return str(result)

    async def query_for_section(self, section_topic: str) -> str:
        """
        Retrieve context specifically for writing a handbook section.
        Uses hybrid mode for the best coverage.
        """
        retrieval_prompt = (
            f"Provide detailed information, data, and key concepts related to: "
            f"{section_topic}. Include specific facts, examples, and relationships."
        )
        return await self.query(retrieval_prompt, mode="hybrid")

    # ── Utility ───────────────────────────────────────────────
    async def test_connection(self) -> bool:
        """Quick health-check: tries the LLM and embedding functions."""
        try:
            resp = await self._llm_func("Say 'ok'.", system_prompt="Reply with a single word.")
            emb = await self._build_embedding_func()(["test"])
            print(f"  LLM response : {resp.strip()}")
            print(f"  Embedding dim: {emb.shape[1]}")
            return True
        except Exception as e:
            print(f"  Connection test failed: {e}")
            return False

    def delete_index(self):
        """Remove the working directory for this document."""
        if os.path.exists(self.working_dir):
            shutil.rmtree(self.working_dir)
