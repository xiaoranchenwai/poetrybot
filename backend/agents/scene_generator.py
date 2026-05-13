"""诗境画面 / 视频生成 · 文案部分

实际视频文件由 /api/video/generate 接口异步生成（见 services/jimeng_video.py），
本智能体只负责生成"我正在为你绘制画面..."的引导文案，并提取意象标签。
"""
import logging
from typing import AsyncIterator, Dict, List

from services.llm_client import LLMClient
from utils.prompts import SCENE_PROMPT

logger = logging.getLogger(__name__)


class SceneGenerator:
    def __init__(self, llm: LLMClient):
        self.llm = llm

    async def describe(
        self, message: str, poem: Dict, history: List[Dict]
    ) -> AsyncIterator[str]:
        prompt = SCENE_PROMPT.format(
            title=poem["title"],
            poem=poem["text"],
            question=message,
        )
        async for chunk in self.llm.stream(
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
        ):
            yield chunk
