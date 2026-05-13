"""朗读评价 · 4 维评分（准确度 / 流畅度 / 节奏感 / 情感表达）"""
import json
import logging
import re
from typing import Dict

from services.llm_client import LLMClient
from utils.prompts import READING_EVAL_PROMPT
from utils.poems import POEM_LIB

logger = logging.getLogger(__name__)


def _grade(total: int) -> str:
    """根据综合分给等级"""
    if total >= 95: return "A+"
    if total >= 90: return "A"
    if total >= 85: return "A-"
    if total >= 80: return "B+"
    if total >= 75: return "B"
    if total >= 70: return "B-"
    return "C"


class ReadingEvaluator:
    def __init__(self, llm: LLMClient):
        self.llm = llm

    async def evaluate(self, transcript: Dict, poem_id: str) -> Dict:
        poem = POEM_LIB.get(poem_id)
        if not poem:
            raise ValueError(f"未知诗作 id: {poem_id}")

        prosody = transcript.get("prosody", {})
        prompt = READING_EVAL_PROMPT.format(
            title=poem["title"],
            poem=poem["text"],
            transcript=transcript.get("text", "（无内容）"),
            speech_rate=prosody.get("speech_rate", 0),
            avg_pause=prosody.get("avg_pause_ms", 0),
        )

        raw = await self.llm.complete(
            messages=[{"role": "user", "content": prompt}],
            max_tokens=600,
            temperature=0.3,
        )
        return self._parse(raw)

    @staticmethod
    def _parse(raw: str) -> Dict:
        """从 LLM 输出中解析 JSON 评分；做兜底"""
        m = re.search(r"\{[\s\S]*\}", raw)
        if not m:
            logger.warning("评分输出无 JSON 段: %s", raw[:120])
            return {"error": "解析失败", "raw": raw}
        try:
            data = json.loads(m.group(0))
        except json.JSONDecodeError as e:
            logger.error("评分 JSON 解析失败: %s", e)
            return {"error": str(e), "raw": raw}

        for k in ("accuracy", "fluency", "rhythm", "emotion"):
            data.setdefault(k, 80)
            data[k] = max(0, min(100, int(data[k])))

        if "total" not in data:
            data["total"] = round(
                (data["accuracy"] + data["fluency"] + data["rhythm"] + data["emotion"]) / 4
            )
        data["grade"] = data.get("grade") or _grade(data["total"])
        data.setdefault("tip", "整体不错，再多练练就更好了！")
        data["items"] = [
            {"name": "准确度", "value": data["accuracy"]},
            {"name": "流畅度", "value": data["fluency"]},
            {"name": "节奏感", "value": data["rhythm"]},
            {"name": "情感表达", "value": data["emotion"]},
        ]
        return data
