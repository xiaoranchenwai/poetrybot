"""通义听悟 ASR + 韵律分析

调用 dashscope SDK 的 Recognition 接口完成语音转写，
并基于句级时间戳计算 speech_rate / avg_pause / total_duration。
"""
import logging
import asyncio
import tempfile
import os
from typing import Dict, List

import dashscope

from config import settings

logger = logging.getLogger(__name__)


class TongyiASR:
    def __init__(self):
        dashscope.api_key = settings.DASHSCOPE_API_KEY
        self.model = settings.ASR_MODEL

    async def transcribe(self, audio_bytes: bytes, content_type: str = "audio/mpeg") -> Dict:
        """语音转写 + 韵律分析（异步包装同步 SDK）"""
        suffix = self._guess_suffix(content_type)
        result = await asyncio.to_thread(self._transcribe_sync, audio_bytes, suffix)

        sentences = result.get("sentences", []) if result else []
        text = "".join(s.get("text", "") for s in sentences)
        prosody = self._analyze_prosody(sentences)

        return {
            "text": text,
            "prosody": prosody,
            "sentences": sentences,
        }

    def _transcribe_sync(self, audio_bytes: bytes, suffix: str) -> Dict:
        with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as f:
            f.write(audio_bytes)
            tmp_path = f.name
        try:
            response = dashscope.audio.asr.Recognition.call(
                model=self.model,
                format=suffix.lstrip("."),
                sample_rate=16000,
                file_path=tmp_path,
            )
            if response.status_code != 200:
                raise RuntimeError(f"ASR 调用失败: {response.message}")
            return response.output
        finally:
            try:
                os.unlink(tmp_path)
            except OSError:
                pass

    @staticmethod
    def _guess_suffix(content_type: str) -> str:
        if "mp3" in content_type or "mpeg" in content_type:
            return ".mp3"
        if "wav" in content_type:
            return ".wav"
        if "webm" in content_type:
            return ".webm"
        return ".mp3"

    @staticmethod
    def _analyze_prosody(sentences: List[Dict]) -> Dict:
        """韵律指标：语速、平均停顿、总时长"""
        if not sentences:
            return {"avg_duration_ms": 0, "avg_pause_ms": 0, "speech_rate": 0, "total_duration_s": 0}

        durations: List[int] = []
        pauses: List[int] = []
        char_count = 0
        for i, s in enumerate(sentences):
            dur = s.get("end_time", 0) - s.get("begin_time", 0)
            durations.append(dur)
            char_count += len(s.get("text", ""))
            if i > 0:
                pauses.append(s["begin_time"] - sentences[i - 1].get("end_time", 0))

        total_dur_s = sum(durations) / 1000 if durations else 0
        return {
            "avg_duration_ms": round(sum(durations) / len(durations)) if durations else 0,
            "avg_pause_ms": round(sum(pauses) / len(pauses)) if pauses else 0,
            "speech_rate": round(char_count / total_dur_s, 2) if total_dur_s > 0 else 0,
            "total_duration_s": round(total_dur_s, 1),
        }
