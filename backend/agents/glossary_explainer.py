"""字词讲解 · 基于 RAG 的注音 + 释义 + 通假 + 译文"""
import logging
from typing import AsyncIterator, Dict, List

from services.llm_client import LLMClient
from services.rag import KnowledgeBase
from utils.prompts import GLOSSARY_PROMPT

logger = logging.getLogger(__name__)


class GlossaryExplainer:
    def __init__(self, llm: LLMClient, kb: KnowledgeBase):
        self.llm = llm
        self.kb = kb

    async def explain(
        self, message: str, poem: Dict, history: List[Dict]
    ) -> AsyncIterator[str]:
        # 1. 从知识库检索原文 + 注疏
        context_chunks = await self.kb.search(
            query=f"{poem['title']} {message}",
            top_k=3,
        )
        kb_context = "\n---\n".join(c["text"] for c in context_chunks) or "（无相关检索）"
        logger.debug("glossary RAG hits=%d", len(context_chunks))

        # 2. 构造提示词
        prompt = GLOSSARY_PROMPT.format(
            title=poem["title"],
            author=poem["author"],
            poem=poem["text"],
            context=kb_context,
            question=message,
        )

        # 3. 流式生成
        async for chunk in self.llm.stream(
            messages=[{"role": "user", "content": prompt}],
            temperature=0.5,
        ):
            yield chunk
