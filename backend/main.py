"""古诗学习助教 API · FastAPI 服务入口

接口：
    GET  /health                       健康检查
    POST /api/chat/stream              流式对话（SSE）
    POST /api/audio/evaluate           上传录音 → ASR + 4 维评分
    POST /api/video/generate           诗境视频生成（异步任务）
    GET  /api/video/status/{task_id}   视频任务状态查询
"""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse, JSONResponse
import uvicorn

from agents.poem_agent import PoemTutorAgent
from services.tongyi_asr import TongyiASR
from services.jimeng_video import JimengVideoClient
from utils.logger import setup_logging
from config import settings

setup_logging()
logger = logging.getLogger(__name__)

agent: PoemTutorAgent | None = None
asr_client: TongyiASR | None = None
video_client: JimengVideoClient | None = None


@asynccontextmanager
async def lifespan(_app: FastAPI):
    global agent, asr_client, video_client
    logger.info("初始化古诗学习助教服务 ...")
    agent = PoemTutorAgent()
    asr_client = TongyiASR()
    video_client = JimengVideoClient()
    await agent.initialize()
    logger.info("✓ 服务已就绪")
    yield
    logger.info("关闭服务 ...")
    await agent.shutdown()


app = FastAPI(
    title="古诗学习助教 API",
    description="基于多模态国产大模型的小学古诗智能伴学体",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health():
    return {"status": "ok", "version": "1.0.0"}


@app.post("/api/chat/stream")
async def chat_stream(
    message: str = Form(..., min_length=1, max_length=500),
    session_id: str = Form(...),
    poem_id: str = Form("lu_zhai"),
):
    """流式对话接口（SSE）"""
    if agent is None:
        raise HTTPException(503, "智能体尚未就绪")
    return StreamingResponse(
        agent.handle_stream(message, session_id, poem_id),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@app.post("/api/audio/evaluate")
async def evaluate_reading(
    audio: UploadFile = File(...),
    poem_id: str = Form(...),
    session_id: str = Form(...),
):
    """朗读评价：录音 → 通义听悟 ASR + 韵律分析 → 4 维评分"""
    allowed = {"audio/mpeg", "audio/mp3", "audio/wav", "audio/x-wav", "audio/webm"}
    if audio.content_type not in allowed:
        raise HTTPException(400, f"不支持的音频格式 {audio.content_type}")

    audio_bytes = await audio.read()
    if len(audio_bytes) > 5 * 1024 * 1024:
        raise HTTPException(413, "录音文件不能超过 5 MB")

    transcript = await asr_client.transcribe(audio_bytes, audio.content_type)
    score = await agent.evaluate_reading(transcript, poem_id, session_id)
    return JSONResponse(score)


@app.post("/api/video/generate")
async def generate_video(
    poem_id: str = Form(...),
    session_id: str = Form(...),
):
    """提交诗境视频生成任务（异步）"""
    task_id = await video_client.submit(poem_id)
    logger.info("session=%s 提交视频任务 task_id=%s", session_id, task_id)
    return {"task_id": task_id, "status": "pending"}


@app.get("/api/video/status/{task_id}")
async def video_status(task_id: str):
    """轮询视频任务状态"""
    return await video_client.query(task_id)


@app.exception_handler(Exception)
async def unhandled_exception(_request, exc: Exception):
    logger.exception("未捕获异常: %s", exc)
    return JSONResponse(
        status_code=500,
        content={"error": "服务内部错误", "detail": str(exc)},
    )


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=settings.PORT,
        log_level=settings.LOG_LEVEL.lower(),
        reload=False,
    )
