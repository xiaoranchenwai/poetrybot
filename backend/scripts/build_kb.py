"""知识库构建脚本

将《王右丞集笺注》等注疏切片入库到 Milvus。
执行：
    python scripts/build_kb.py
"""
import asyncio
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from services.rag import KnowledgeBase
from utils.poems import POEM_LIB
from utils.logger import setup_logging


async def main():
    setup_logging()
    kb = KnowledgeBase()
    await kb.connect()

    items = []

    # 1. 入库原诗
    for pid, poem in POEM_LIB.items():
        items.append({
            "text": f"《{poem['title']}》（{poem['author']}）：{poem['text']}",
            "source": "原诗",
            "poem_id": pid,
        })

    # 2. 入库注疏（从外部 JSON 文件）
    annot_file = Path(__file__).parent / "annotations.json"
    if annot_file.exists():
        annotations = json.loads(annot_file.read_text(encoding="utf-8"))
        for entry in annotations:
            items.append({
                "text": entry["content"],
                "source": entry.get("source", "笺注"),
                "poem_id": entry["poem_id"],
            })
    else:
        print(f"⚠ 注疏文件 {annot_file} 不存在，仅入库原诗")

    print(f"准备入库 {len(items)} 条")
    await kb.insert(items)
    await kb.close()
    print("✓ 知识库构建完成")


if __name__ == "__main__":
    asyncio.run(main())
