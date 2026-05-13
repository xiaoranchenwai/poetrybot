# 古诗学习助教（Poem Tutor Agent）

> 基于多模态国产大模型的小学古诗智能伴学体  
> An AI-powered classical Chinese poetry tutoring agent for primary school students.

[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/)
[![Node](https://img.shields.io/badge/node-20+-green.svg)](https://nodejs.org/)
[![React](https://img.shields.io/badge/react-18-61dafb.svg)](https://react.dev/)
[![FastAPI](https://img.shields.io/badge/fastapi-0.115-009688.svg)](https://fastapi.tiangolo.com/)

---

## ✨ 项目简介

「古诗学习助教」是面向小学高年级语文古诗教学场景的多模态教育智能体，旨在为每一位学生提供随时可用的「1 对 1 古诗陪伴老师」。学生在浏览器或移动端打开应用后，可与 AI 助教「小智」进行多轮对话，完成 **听范读 → 自朗读 → 评得失 → 解字词 → 观画面 → 悟作者** 的完整学习闭环。

### 四大核心能力

| 能力 | 说明 | 技术栈 |
|---|---|---|
| 🎤 朗读评价 | 学生录音 → ASR + 韵律分析 → 4 维评分（准确度 / 流畅度 / 节奏 / 情感）+ 改进建议 | 通义听悟 ASR + DeepSeek-V3 |
| 📝 字词讲解 | 难字注音、释义、通假说明、白话译文（RAG 增强，权威可溯源） | DeepSeek-V3 + Milvus + BGE-large-zh |
| 🎬 诗境视频 | 提取诗中意象 → 文生视频生成中国山水写意动画 | 即梦 AI（火山引擎） |
| 👤 作者背景 | 作者档案、生平、流派、情感分析标签云 | DeepSeek-V3 + Milvus RAG |

### 完全国产化技术栈

- **LLM**：DeepSeek-V3 / 智谱清言 GLM-4
- **ASR**：通义听悟（Paraformer）
- **文生视频**：火山引擎即梦 AI
- **向量库**：Milvus 2.4
- **嵌入模型**：BGE-large-zh-v1.5
- **会话缓存**：Redis 7
- **后端**：Python 3.11 + FastAPI
- **前端**：React 18 + TypeScript + Vite

---

## 🏗 系统架构

```
┌────────────────────────────────────────────────┐
│           用户浏览器 / 移动端 H5                │
└───────────────────┬────────────────────────────┘
                    │ HTTPS
        ┌───────────▼──────────────┐
        │   Nginx (frontend)       │ ─ 托管 React 静态资源
        │   /api/* → backend:8000  │
        └───────────┬──────────────┘
                    │
   ┌────────────────▼──────────────────┐
   │  FastAPI (backend, :8000)         │
   │  ┌─────────────────────────────┐  │
   │  │  PoemTutorAgent (编排器)    │  │
   │  │  ├─ IntentClassifier        │  │
   │  │  ├─ ReadingEvaluator        │  │
   │  │  ├─ GlossaryExplainer       │  │
   │  │  ├─ SceneGenerator          │  │
   │  │  └─ AuthorIntroducer        │  │
   │  └─────────────────────────────┘  │
   └──┬──────────┬──────────┬──────┬───┘
      │          │          │      │
   ┌──▼────┐ ┌───▼───┐ ┌────▼───┐ ┌▼──────┐
   │ LLM   │ │通义听 │ │即梦 AI │ │Milvus │
   │ API   │ │悟 ASR │ │视频    │ │ +BGE  │
   └───────┘ └───────┘ └────────┘ └───────┘
                                       ▲
                                  ┌────┴────┐
                                  │  Redis  │ ← 会话历史
                                  └─────────┘
```

---

## 📂 目录结构

```
code/
├── README.md
├── docker-compose.yml
├── .gitignore
├── backend/                      # FastAPI 后端
│   ├── main.py                   # 应用入口
│   ├── config.py                 # 统一配置
│   ├── requirements.txt          # Python 依赖
│   ├── Dockerfile                # 后端镜像
│   ├── .env.example              # 环境变量模板
│   ├── agents/                   # 智能体模块
│   │   ├── poem_agent.py         # 主编排器
│   │   ├── intent_classifier.py  # 意图分类
│   │   ├── reading_evaluator.py  # 朗读评价
│   │   ├── glossary_explainer.py # 字词讲解
│   │   ├── scene_generator.py    # 视频生成（文案）
│   │   └── author_introducer.py  # 作者背景
│   ├── services/                 # 外部服务客户端
│   │   ├── llm_client.py         # DeepSeek / GLM-4
│   │   ├── tongyi_asr.py         # 通义听悟 ASR
│   │   ├── jimeng_video.py       # 即梦视频
│   │   └── rag.py                # Milvus + BGE
│   ├── utils/                    # 工具
│   │   ├── prompts.py            # 提示词集中管理
│   │   ├── poems.py              # 诗作元数据
│   │   └── logger.py             # 结构化日志
│   └── scripts/
│       └── build_kb.py           # 知识库构建脚本
└── frontend/                     # React 前端
    ├── package.json
    ├── vite.config.ts
    ├── tsconfig.json
    ├── index.html
    ├── Dockerfile                # 前端镜像（Nginx）
    ├── nginx.conf
    └── src/
        ├── main.tsx
        ├── App.tsx
        ├── App.css
        ├── api/
        │   ├── client.ts         # SSE + REST 客户端
        │   └── types.ts
        └── components/
            ├── ChatWindow.tsx    # 主对话窗口
            ├── MessageBubble.tsx
            ├── ScoreCard.tsx     # 朗读评分卡（SVG 圆环 + 进度条）
            ├── VoiceRecorder.tsx # MediaRecorder 录音
            └── VideoCard.tsx     # AI 视频卡（生成中蒙层 + 播放）
```

---

## 🚀 快速启动

### 前置要求

- Docker 20.10+
- Docker Compose v2.0+
- 国产大模型 API Key（DeepSeek / 通义听悟 / 即梦 AI 至少各一份）

### 一键启动

```bash
# 1. 克隆代码
git clone https://github.com/<your-org>/poem-tutor.git
cd poem-tutor/code

# 2. 配置环境变量
cp backend/.env.example backend/.env
# 编辑 backend/.env，填入大模型 API Key

# 3. 一键启动全部服务
docker-compose up -d --build

# 4. 初始化知识库（首次启动）
docker exec -it poem-backend python scripts/build_kb.py

# 5. 浏览器访问
# 前端：http://localhost
# API 文档：http://localhost:8000/docs
```

### 本地开发（不用 Docker）

**后端**

```bash
cd backend
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
cp .env.example .env
# 编辑 .env 填入 API Key
uvicorn main:app --reload --port 8000
```

**前端**

```bash
cd frontend
npm install --registry=https://registry.npmmirror.com
npm run dev
# 访问 http://localhost:5173（vite.config.ts 已配置 /api 代理到后端 :8000）
```

---

## 📚 API 简述

| 方法 | 路径 | 说明 |
|---|---|---|
| GET | `/health` | 健康检查 |
| POST | `/api/chat/stream` | 流式对话（SSE，自动按意图路由到 4 个分支） |
| POST | `/api/audio/evaluate` | 上传录音 → 4 维评分 |
| POST | `/api/video/generate` | 提交诗境视频生成任务（异步） |
| GET | `/api/video/status/{task_id}` | 轮询视频任务状态 |

完整接口文档启动后访问 <http://localhost:8000/docs>（FastAPI 自动生成的 Swagger UI）。

---

## 🔧 环境变量

| 变量 | 必填 | 说明 |
|---|---|---|
| `DEEPSEEK_API_KEY` | ✓ | DeepSeek 平台 API Key |
| `DASHSCOPE_API_KEY` | ✓ | 通义听悟 ASR Key |
| `JIMENG_AK` / `JIMENG_SK` | ✓ | 火山引擎即梦 AK / SK |
| `GLM_API_KEY` | ○ | 智谱 GLM-4 备用 Key |
| `MILVUS_HOST` / `MILVUS_PORT` | ✓ | 向量库连接（docker-compose 内部为 `milvus:19530`） |
| `REDIS_URL` | ✓ | 会话缓存（docker-compose 内部为 `redis://redis:6379/0`） |
| `EMBED_MODEL` | ○ | 嵌入模型，默认 `BAAI/bge-large-zh-v1.5` |
| `EMBED_DEVICE` | ○ | `cpu` / `cuda` / `mps` |
| `LOG_LEVEL` | ○ | 默认 `INFO` |

完整清单见 `backend/.env.example`。

---

## 🧪 扩展更多诗作

1. 编辑 `backend/utils/poems.py`，按既有 schema 追加诗作元数据。
2. 在 `backend/scripts/annotations.json` 补充该诗作的笺注（可选）。
3. 重跑：

   ```bash
   docker exec -it poem-backend python scripts/build_kb.py
   ```

4. 前端无需改动，会自动从后端获取最新诗作列表。

---

## 📄 许可证

[MIT License](LICENSE)

---

## 🙏 致谢

- 《王右丞集笺注》—— 知识库语料来源
- DeepSeek / 智谱清言 / 通义听悟 / 即梦 AI / Milvus / BGE / FastAPI / React 等开源项目与服务
