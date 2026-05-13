"""RAG 知识库 · BGE 嵌入 + Milvus 向量检索"""
import asyncio
import logging
from typing import List, Dict, Optional

from pymilvus import (
    connections, Collection, utility,
    FieldSchema, CollectionSchema, DataType,
)
from sentence_transformers import SentenceTransformer

from config import settings

logger = logging.getLogger(__name__)


class BGEEmbedder:
    """本地嵌入模型（BGE-large-zh-v1.5，1024 维）"""

    def __init__(self, model_name: str = None, device: str = None):
        self.model_name = model_name or settings.EMBED_MODEL
        self.device = device or settings.EMBED_DEVICE
        self._model: Optional[SentenceTransformer] = None

    @property
    def model(self) -> SentenceTransformer:
        if self._model is None:
            logger.info("加载嵌入模型 %s 到 %s", self.model_name, self.device)
            self._model = SentenceTransformer(self.model_name, device=self.device)
        return self._model

    def embed(self, text: str) -> List[float]:
        """单条文本嵌入（BGE 推荐前缀）"""
        prefixed = f"为这个句子生成表示以用于检索相关文章：{text}"
        vec = self.model.encode([prefixed], normalize_embeddings=True)[0]
        return vec.tolist()

    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        return self.model.encode(
            texts, normalize_embeddings=True, batch_size=16
        ).tolist()


class KnowledgeBase:
    """Milvus 向量库封装"""

    def __init__(self, collection: str = None):
        self.collection_name = collection or settings.MILVUS_COLLECTION
        self.collection: Optional[Collection] = None
        self.embedder = BGEEmbedder()

    async def connect(self):
        await asyncio.to_thread(
            connections.connect,
            "default",
            host=settings.MILVUS_HOST,
            port=settings.MILVUS_PORT,
        )
        if not utility.has_collection(self.collection_name):
            self._create_collection()
        self.collection = Collection(self.collection_name)
        await asyncio.to_thread(self.collection.load)
        logger.info("✓ 已连接 Milvus 集合 %s", self.collection_name)

    def _create_collection(self):
        fields = [
            FieldSchema("id", DataType.INT64, is_primary=True, auto_id=True),
            FieldSchema("text", DataType.VARCHAR, max_length=2000),
            FieldSchema("source", DataType.VARCHAR, max_length=200),
            FieldSchema("poem_id", DataType.VARCHAR, max_length=64),
            FieldSchema("embedding", DataType.FLOAT_VECTOR, dim=1024),
        ]
        schema = CollectionSchema(fields, description="王维古诗 RAG 知识库")
        c = Collection(name=self.collection_name, schema=schema)
        c.create_index(
            field_name="embedding",
            index_params={
                "metric_type": "COSINE",
                "index_type": "HNSW",
                "params": {"M": 16, "efConstruction": 200},
            },
        )
        logger.info("已创建 Milvus 集合 %s", self.collection_name)

    async def search(self, query: str, top_k: int = 3) -> List[Dict]:
        if not self.collection:
            raise RuntimeError("KnowledgeBase 未连接")
        vec = await asyncio.to_thread(self.embedder.embed, query)
        results = await asyncio.to_thread(
            self.collection.search,
            data=[vec],
            anns_field="embedding",
            param={"metric_type": "COSINE", "params": {"ef": 64}},
            limit=top_k,
            output_fields=["text", "source", "poem_id"],
        )
        return [
            {
                "text": hit.entity.get("text"),
                "source": hit.entity.get("source"),
                "poem_id": hit.entity.get("poem_id"),
                "score": float(hit.score),
            }
            for hit in results[0]
        ]

    async def insert(self, items: List[Dict]):
        """批量入库（用于知识库构建脚本）"""
        if not self.collection:
            raise RuntimeError("KnowledgeBase 未连接")
        texts = [it["text"] for it in items]
        vectors = await asyncio.to_thread(self.embedder.embed_batch, texts)
        data = [
            texts,
            [it.get("source", "") for it in items],
            [it.get("poem_id", "") for it in items],
            vectors,
        ]
        await asyncio.to_thread(self.collection.insert, data)
        await asyncio.to_thread(self.collection.flush)
        logger.info("已入库 %d 条", len(items))

    async def close(self):
        await asyncio.to_thread(connections.disconnect, "default")
