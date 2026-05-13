"""古诗学习助教主智能体（编排器）

职责：
1. 接收前端用户消息
2. 通过 IntentClassifier 判定意图
3. 路由到对应分支：朗读评价 / 字词讲解 / 视频生成 / 作者背景
4. 流式返回结果（SSE）
5. 在 Redis 中维护会话历史
"""
import json
import logging
from typing import AsyncIterator, Dict, List, Optional

import redis.asyncio as redis

from .intent_classifier import IntentClassifier
from .reading_evaluator import ReadingEvaluator
from .glossary_explainer import GlossaryExplainer
from .scene_generator import SceneGenerator
from .author_introducer import AuthorIntroducer
from services.llm_client import LLMClient
from services.rag import KnowledgeBase
from utils.prompts import GENERAL_SYSTEM_PROMPT
from utils.poems import POEM_LIB
from config import settings

logger = logging.getLogger(__name__)


class PoemTutorAgent:
    """古诗学习助教 · 多分支编排"""

    def __init__(self):
        self.llm = LLMClient(
            api_key=settings.DEEPSEEK_API_KEY,
            base_url=settings.DEEPSEEK_BASE_URL,
            model=settings.DEEPSEEK_MODEL,
        )
        self.kb = KnowledgeBase(collection=settings.MILVUS_COLLECTION)
        self.classifier = IntentClassifier(self.llm)
        self.evaluator = ReadingEvaluator(self.llm)
        self.glossary = GlossaryExplainer(self.llm, self.kb)
        self.scene = SceneGenerator(self.llm)
        self.author = AuthorIntroducer(self.llm, self.kb)
        self.redis: Optional[redis.Redis] = None

    async def initialize(self):
        self.redis = redis.from_url(settings.REDIS_URL, decode_responses=True)
        await self.kb.connect()
        logger.info("PoemTutorAgent 初始化完成")

    async def shutdown(self):
        if self.redis:
            await self.redis.aclose()
        await self.kb.close()
        await self.llm.aclose()

    # ----------- 会话历史 -----------
    async def _get_history(self, session_id: str) -> List[Dict]:
        if not self.redis:
            return []
        raw = await self.redis.get(f"session:{session_id}")
        return json.loads(raw) if raw else []

    async def _save_history(self, session_id: str, history: List[Dict]):
        if not self.redis:
            return
        history = history[-settings.MAX_HISTORY_TURNS:]
        await self.redis.setex(
            f"session:{session_id}",
            settings.SESSION_TTL_SECONDS,
            json.dumps(history, ensure_ascii=False),
        )

    # ----------- 主入口 -----------
    async def handle_stream(
        self, message: str, session_id: str, poem_id: str = "lu_zhai"
    ) -> AsyncIterator[str]:
        """SSE 流式接口"""
        history = await self._get_history(session_id)
        history.append({"role": "user", "content": message})

        intent = await self.classifier.classify(message, history)
        logger.info("session=%s intent=%s msg=%s", session_id, intent, message[:30])
        yield self._sse({"type": "intent", "value": intent})

        poem = POEM_LIB.get(poem_id, POEM_LIB["lu_zhai"])
        full_reply = ""

        try:
            if intent == "glossary":
                iterator = self.glossary.explain(message, poem, history)
            elif intent == "scene":
                iterator = self.scene.describe(message, poem, history)
            elif intent == "author":
                iterator = self.author.introduce(message, poem, history)
            else:
                iterator = self._general_reply(message, history)

            async for chunk in iterator:
                full_reply += chunk
                yield self._sse({"type": "delta", "text": chunk})

        except Exception as e:
            logger.exception("分支处理失败")
            yield self._sse({"type": "error", "message": str(e)})

        history.append({"role": "assistant", "content": full_reply})
        await self._save_history(session_id, history)
        yield self._sse({"type": "done"})

    async def _general_reply(self, message: str, history: List[Dict]) -> AsyncIterator[str]:
        msgs = history[-6:]
        async for chunk in self.llm.stream(msgs, system=GENERAL_SYSTEM_PROMPT):
            yield chunk

    # ----------- 朗读评价 -----------
    async def evaluate_reading(self, transcript: Dict, poem_id: str, session_id: str) -> Dict:
        score = await self.evaluator.evaluate(transcript, poem_id)
        history = await self._get_history(session_id)
        poem = POEM_LIB.get(poem_id, POEM_LIB["lu_zhai"])
        history.append({"role": "user", "content": f"[语音消息] 朗读了《{poem['title']}》"})
        history.append({
            "role": "assistant",
            "content": f"已收到朗读，综合 {score.get('total', '?')} 分（{score.get('grade', '?')}）",
        })
        await self._save_history(session_id, history)
        return score

    @staticmethod
    def _sse(payload: Dict) -> str:
        return f"data: {json.dumps(payload, ensure_ascii=False)}\n\n"
