"""作者背景 + 情感分析"""
import logging
from typing import AsyncIterator, Dict, List

from services.llm_client import LLMClient
from services.rag import KnowledgeBase
from utils.prompts import AUTHOR_PROMPT

logger = logging.getLogger(__name__)


class AuthorIntroducer:
    def __init__(self, llm: LLMClient, kb: KnowledgeBase):
        self.llm = llm
        self.kb = kb

    async def introduce(
        self, message: str, poem: Dict, history: List[Dict]
    ) -> AsyncIterator[str]:
        chunks = await self.kb.search(
            query=f"{poem['author']} 生平 创作背景 {poem['title']}",
            top_k=3,
        )
        context = "\n---\n".join(c["text"] for c in chunks) or "（无相关检索）"

        prompt = AUTHOR_PROMPT.format(
            author=poem["author"],
            title=poem["title"],
            context=context,
            question=message,
        )
        async for chunk in self.llm.stream(
            messages=[{"role": "user", "content": prompt}],
            temperature=0.6,
        ):
            yield chunk
