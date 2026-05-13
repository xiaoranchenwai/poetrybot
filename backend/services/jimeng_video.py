"""即梦 AI 文生视频客户端（火山引擎签名 + 异步任务）"""
import asyncio
import logging
from typing import Dict

from volcengine.visual.VisualService import VisualService

from config import settings
from utils.poems import POEM_LIB

logger = logging.getLogger(__name__)


class JimengVideoClient:
    """火山引擎即梦 t2v 文生视频"""

    def __init__(self):
        self.service = VisualService()
        if settings.JIMENG_AK and settings.JIMENG_SK:
            self.service.set_ak(settings.JIMENG_AK)
            self.service.set_sk(settings.JIMENG_SK)
        else:
            logger.warning("即梦 AK/SK 未配置")

    async def submit(self, poem_id: str) -> str:
        """提交生成任务，返回 task_id"""
        poem = POEM_LIB.get(poem_id)
        if not poem:
            raise ValueError(f"未知诗作: {poem_id}")

        prompt = self._build_prompt(poem)
        body = {
            "req_key": settings.JIMENG_REQ_KEY,
            "prompt": prompt,
            "duration_ms": 20000,
            "aspect_ratio": "16:9",
            "style_id": "chinese_landscape",
            "negative_prompt": "现代建筑, 人物特写, 文字水印, 低分辨率",
        }
        result = await asyncio.to_thread(
            self.service.cv_sync2async_submit_task, body
        )
        if result.get("code") != 10000:
            raise RuntimeError(f"提交失败: {result.get('message')}")
        return result["data"]["task_id"]

    async def query(self, task_id: str) -> Dict:
        """查询任务进度"""
        result = await asyncio.to_thread(
            self.service.cv_sync2async_get_result,
            {"req_key": settings.JIMENG_REQ_KEY, "task_id": task_id},
        )
        data = result.get("data", {})
        return {
            "task_id": task_id,
            "status": data.get("status", "unknown"),
            "video_url": data.get("video_url"),
            "progress": data.get("progress", 0),
        }

    @staticmethod
    def _build_prompt(poem: Dict) -> str:
        """从诗作 metadata 构造文生视频提示词"""
        scene_map = {
            "lu_zhai": (
                "幽深空山，夕阳的余晖斜射过茂密森林，洒在覆满青苔的山石上，"
                "远处隐约可闻人语之声，画面禅意悠远；中国水墨写意风格，4K，电影级运镜"
            ),
            "shanju_qiu_ming": (
                "雨后山林清新明净，皓月当空照在松林间，山泉从巨石上潺潺流过，"
                "竹林深处传来浣衣女子的笑语，渔舟从荷塘中划出"
            ),
            "deng_guan_que_lou": (
                "夕阳贴着山峦缓缓沉落，黄河奔腾向东汇入大海，"
                "诗人登上鹳雀楼远眺，画面气势恢宏"
            ),
        }
        return scene_map.get(
            poem.get("id", ""),
            f"根据《{poem['title']}》（{poem['author']}）描绘的中国山水意境，水墨写意风格",
        )
