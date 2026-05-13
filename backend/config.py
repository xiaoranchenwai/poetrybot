"""统一配置 · 基于 pydantic-settings 从环境变量加载"""
from pathlib import Path
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    # ====== 服务参数 ======
    PORT: int = 8000
    CORS_ORIGINS: List[str] = ["*"]
    LOG_LEVEL: str = "INFO"

    # ====== 大语言模型 ======
    DEEPSEEK_API_KEY: str = ""
    DEEPSEEK_BASE_URL: str = "https://api.deepseek.com/v1"
    DEEPSEEK_MODEL: str = "deepseek-chat"

    GLM_API_KEY: str = ""
    GLM_BASE_URL: str = "https://open.bigmodel.cn/api/paas/v4"
    GLM_MODEL: str = "glm-4-air"

    # ====== 通义听悟 ASR ======
    DASHSCOPE_API_KEY: str = ""
    ASR_MODEL: str = "paraformer-realtime-v2"

    # ====== 火山引擎 · 即梦视频 ======
    JIMENG_AK: str = ""
    JIMENG_SK: str = ""
    JIMENG_REGION: str = "cn-north-1"
    JIMENG_REQ_KEY: str = "jimeng_t2v_v30"

    # ====== 向量库（Milvus）======
    MILVUS_HOST: str = "localhost"
    MILVUS_PORT: int = 19530
    MILVUS_COLLECTION: str = "wangwei_poems"

    # ====== 嵌入模型 ======
    EMBED_MODEL: str = "BAAI/bge-large-zh-v1.5"
    EMBED_DEVICE: str = "cpu"

    # ====== Redis（会话缓存）======
    REDIS_URL: str = "redis://localhost:6379/0"
    SESSION_TTL_SECONDS: int = 86400

    # ====== 业务参数 ======
    MAX_HISTORY_TURNS: int = 20

    # ====== 路径 ======
    BASE_DIR: Path = Path(__file__).parent
    POEM_DATA_PATH: Path = BASE_DIR / "data" / "poems.json"


settings = Settings()
