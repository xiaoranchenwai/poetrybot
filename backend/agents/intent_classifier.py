"""意图分类器

将用户消息分到 5 类：glossary / scene / author / reading / general
"""
import logging
from typing import List, Dict

from services.llm_client import LLMClient
from utils.prompts import INTENT_PROMPT

logger = logging.getLogger(__name__)

VALID_INTENTS = {"glossary", "scene", "author", "reading", "general"}


class IntentClassifier:
    def __init__(self, llm: LLMClient):
        self.llm = llm

    async def classify(self, message: str, history: List[Dict]) -> str:
        try:
            recent = "\n".join(
                f"{m['role']}: {m['content'][:60]}"
                for m in history[-3:]
            )
            user_input = f"对话上下文:\n{recent}\n\n最新消息: {message}\n\n意图（小写）："
            result = await self.llm.complete(
                messages=[{"role": "user", "content": user_input}],
                system=INTENT_PROMPT,
                max_tokens=10,
                temperature=0.0,
            )
            intent = result.strip().lower().rstrip("。.!?，,")
            return intent if intent in VALID_INTENTS else "general"
        except Exception as e:
            logger.warning("意图分类失败 fallback=general: %s", e)
            return "general"
