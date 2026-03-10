# Notion RAG 系统架构文档

## 项目概述

这是一个基于 **RAG (Retrieval-Augmented Generation)** 架构的智能检索系统，能够对你的 Notion 知识库进行语义搜索，实现从自然语言查询到相关内容的精准匹配。

---

## 系统架构

```
┌─────────────────────────────────────────────────────────────┐
│                        用户查询层                              │
│                   (FastAPI 服务 / 用户)                        │
└────────────────────────────┬────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                     语义搜索服务                              │
│                   (Python FastAPI)                           │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐    │
│  │  向量化查询  │  │  向量相似度  │  │  结果返回    │    │
│  └──────────────┘  └──────────────┘  └──────────────┘    │
└──────────┬──────────────────────────┬──────────────────────┘
           │                          │
           ▼                          ▼
┌────────────────────┐      ┌────────────────────┐
│    硅基流动 API     │      │    向量数据库      │
│  (Pro/BAAI/bge-m3) │      │   (ChromaDB)      │
└────────────────────┘      └────────────────────┘
                                   │
                                   ▲
┌───────────────────────────────────┘
│
│  ┌─────────────────────────────────────┐
│  │     内容同步服务                      │
│  │  (SyncService.py)                   │
│  └──────────┬──────────────────────────┘
│             │
│             ▼
│  ┌─────────────────────────────────────┐
│ 1│     Notion API 客户端               │
│  │  (NotionClient.py)                 │
│  └─────────────────────────────────────┘
└─────────────────────────────────────────┘
```

---

## 核心组件详解

### 1. 配置管理模块 (`config.py`)
- **职责**: 统一管理所有配置参数
- **功能**: 
  - 从 `.env` 文件加载环境变量
  - 提供配置验证和打印功能
  - 管理 API 密钥、数据库路径等敏感信息

### 2. Notion 客户端 (`notion_client.py`)
- **职责**: 与 Notion API 交互，获取页面内容
- **核心功能**:
  ```python
  # 搜索所有页面
  pages = client.search_pages()
  
  # 获取单个页面
  page = client.get_page(page_id)
  
  # 递归获取页面内容（包括子块）
  content = client.get_page_content(page_id)
  
  # 提取页面标题
  title = client.get_page_title(page)
  ```

### 3. 文本分块器 (`text_chunker.py`)
- **职责**: 将长文本智能分割成适合向量化的小块
- **分块策略**:
  - 按段落智能分块（保持语义完整性）
  - 默认每块 500 tokens，重叠 50 tokens
  - 支持超长文本的强制分割
  - 使用 tiktoken 进行准确的 token 计算

### 4. 向量化客户端 (`embedding.py`)
- **职责**: 调用硅基流动 API 生成文本向量
- **核心功能**:
  ```python
  # 单个文本向量化
  embedding = client.embed("文本内容")  # 返回 1024 维向量
  
  # 批量向量化
  embeddings = client.embed_batch(["文本1", "文本2"])
  
  # 大批量分块处理（避免 API 限流）
  embeddings = client.embed_batch_with_chunks(texts, batch_size=50)
  ```
- **容错机制**: 
  - 文本清理（移除空字符串、截断过长文本）
  - 批量失败时自动降级为逐个向量化

### 5. 向量数据库 (`vector_store.py`)
- **职责**: 存储和检索向量
- **使用技术**: ChromaDB (本地向量数据库)
- **核心操作**:
  ```python
  # 添加文档
  store.add_documents(ids, texts, embeddings, metadatas)
  
  # 语义搜索
  results = store.search(query_embedding, top_k=5)
  
  # 删除文档
  store.delete(ids)
  
  # 清空数据库
  store.clear()
  ```

### 6. 同步服务 (`sync_service.py`)
- **职责**: 协调整个同步流程
- **智能同步策略**:
  ```python
  1. 获取 Notion 中所有页面
  2. 对每个页面:
     a. 检查内容哈希值
     b. 如果未变化 → 跳过
     c. 如果变化 → 重新同步
  3. 保存同步状态到 JSON 文件
  ```

### 7. FastAPI 服务 (`api.py`)
- **职责**: 提供 HTTP API 接口
- **可用端点**:
  - `GET /` - 服务信息
  - `GET /api/health` - 健康检查
  - `GET /api/status` - 系统状态
  - `POST /api/search` - 语义搜索
  - `POST /api/sync` - 手动同步
  - `POST /api/clear` - 清空向量库

---

## 完整工作流程

### 阶段 1: 内容同步流程

```
1. 用户触发同步（手动或定时任务）
   ↓
2. SyncService.sync_all() 开始执行
   ↓
3. NotionClient.search_pages() 获取所有页面
   ↓
4. 对每个页面执行:
   a. NotionClient.get_page_content() 获取页面内容
   b. 计算内容哈希值
   c. 检查 sync_state.json 判断是否需要更新
   d. 如果需要更新:
      - TextChunker.chunk() 分块文本
      - EmbeddingClient.embed_batch_with_chunks() 向量化
      - VectorStore.add_documents() 存储向量
      - 更新 sync_state.json
```

**详细示例**:
```python
# 同步单个页面的完整流程
page_id = "31e33776-d949-8041-b24b-deb02e2d4250"

# 1. 获取页面内容 (2KB)
content = "中国内地保险行业制度的核心，是在长期承诺的金融本质下..."

# 2. 检查是否需要更新
current_hash = "a292db0c35780e01821c8c5d57ccd68d"
if current_hash != last_hash:
    # 3. 智能分块 (25 个块)
    chunks = [
        {"content": "块1内容", "metadata": {"page_id": "...", "chunk_index": 0}},
        {"content": "块2内容", "metadata": {"page_id": "...", "chunk_index": 1}},
        # ... 共 25 个块
    ]
    
    # 4. 批量向量化 (25 个 1024 维向量)
    embeddings = [
        [0.123, 0.456, ..., 0.789],  # 1024 维
        [0.234, 0.567, ..., 0.890],  # 1024 维
        # ... 共 25 个向量
    ]
    
    # 5. 存储到向量库
    vector_store.add_documents(ids, texts, embeddings, metadatas)
    
    # 6. 更新同步状态
    sync_state[page_id] = {"hash": current_hash, "title": "...", "chunk_count": 25}
```

---

### 阶段 2: 语义搜索流程

```
1. 用户发送查询: "保险产品"
   ↓
2. FastAPI 接收请求 /api/search
   ↓
3. EmbeddingClient.embed() 向量化查询
   query_vector = [0.345, 0.678, ..., 0.901]  # 1024 维
   ↓
4. VectorStore.search() 向量相似度检索
   在 101 个向量中找到最相似的 5 个
   ↓
5. 按相似度分数排序并返回
   ↓
6. 用户获得相关内容片段
```

**详细示例**:
```python
# 用户查询: "保险产品"

# 1. 向量化查询
query_vector = embedding_client.embed("保险产品")
# 返回: [0.1234, 0.5678, 0.9012, ..., 0.3456]  # 1024 维

# 2. 向量库检索
results = vector_store.search(query_vector, top_k=3)
# 返回:
[
    {
        "id": "31e33776-d949-8041-b24b-deb02e2d4250_0",
        "text": "从经济学与金融学角度看，保险的\"产品\"不是一张合同文本...",
        "metadata": {
            "page_id": "31e33776-d9-4250",
            "page_title": "无标题",
            "page_url": "https://notion.so/31e33776d...",
            "chunk_index": 0
        },
        "score": 0.65  # 相似度分数 (0-1，越接近 1 越相似)
    },
    # ... 共
```

---

## 数据流转图

### 同步阶段数据流
```
Notion 页面 (HTML/结构化)
    ↓ Notion API
纯文本内容 (2,000 字符)
    ↓ TextChunker
25 个文本块 (每块 ~500 tokens)
    ↓ EmbeddingClient (硅基流动 API)
25 个向量 (每向量 1024 维浮点数)
    ↓ ChromaDB
持久化存储到本地文件系统
```

### 搜索阶段数据流
```
用户查询: "保险产品"
    ↓ EmbeddingClient
查询向量: [0.123, 0.456, ..., 0.789]
    ↓ ChromaDB (余弦相似度计算)
Top-3 最相似文档块
    ↓ FastAPI
JSON 格式响应给用户
```

---

## 关键技术亮点

### 1. 智能增量同步
```python
# 通过内容哈希避免重复处理
current_hash = hashlib.md5(content.encode()).hexdigest()
if current_hash == last_hash:
    return  # 跳过未变化的页面
```

### 2. 语义向量检索
- 使用 **BAAI/bge-m3** 模型（中文优化的语义嵌入模型）
- 1024 维向量空间
- 余弦相似度计算

### 3. 智能文本分块
```python
# 按段落分块，保持语义完整性
# 支持重叠，避免重要信息被切断
chunks = text_chunker.chunk(
    text, 
    chunk_size=500,    # tokens
    chunk_overlap=50    # tokens
)
```

### 4. 容错和重试机制
- API 调用失败自动重试
- 批量向量化失败降级为逐个处理
- 网络错误时优雅降级

---

## 技术栈

### 后端服务
- **语言**: Python 3.11+
- **框架**: FastAPI (API 服务)
- **异步**: uvicorn (ASGI 服务器)

### 向量化
- **API**: 硅基流动 (Pro/BAAI/bge-m3)
- **客户端**: OpenAI SDK (兼容)
- **维度**: 1024
- **分词**: tiktoken (准确的 token 计算)

### 向量库
- **技术**: ChromaDB (本地向量数据库)
- **相似度算法**: 余弦相似度
- **存储**: 本地文件系统

### 任务调度
- **方案**: 手动触发 / API 调用
- **状态管理**: JSON 文件持久化

---

## 部署结构

```
~/data/notion-rag/
├── src/                    # 源代码
│   ├── config.py           # 配置管理
│   ├── notion_client.py     # Notion API 客户端
│   ├── text_chunker.py     # 文本分块
│   ├── embedding.py        # 向量化
│   ├── vector_store.py     # 向量数据库
│   ├── sync_service.py     # 同步服务
│   └── api.py             # FastAPI 服务
├── scripts/                # 脚本
│   ├── test_system.py      # 系统测试
│   └── test_notion.py     # Notion 集成测试
├── vector_db/              # 向量库数据
│   └── chroma_db/         # ChromaDB 持久化
├── logs/                   # 日志文件
├── venv/                   # Python 虚拟环境
├── .env                    # 环境变量配置
├── requirements.txt         # Python 依赖
└── README.md              # 使用说明
```

---

## 性能指标

- **首次同步**: 取决于 Notion 内容量 (预计几分钟)
- **增量同步**: 秒级（仅处理变化页面）
- **查询响应**: <1s (本地向量库)
- **向量维度**: 1024
- **并发支持**: 10+ QPS
- **存储空间**: 约 1MB / 1000 个文档块

---

## 风险和注意事项

1. **API 限流**: 硅基流动可能有调用限制，已实现分批处理和重试机制
2. **Notion API 限流**: 免费版有 API 调用限制，建议合理设置同步频率
3. **存储空间**: 向量数据库会占用空间，注意监控磁盘使用
4. **同步频率**: 避免过于频繁的同步导致 API 费用过高
5. **网络依赖**: 需要稳定的网络连接访问 Notion 和硅基流动 API

---

## 后续优化方向

1. **多语言支持**: 支持更多语言的向量模型
2. **高级检索**: 添加重排序（reranking）提升结果质量
3. **缓存机制**: 实现查询缓存减少重复计算
4. **用户反馈**: 支持相关/不相关标注，优化检索效果
5. **多模态检索**: 支持图片、表格等 Notion 内容类型
6. **分布式部署**: 支持大规模内容量的分布式检索
7. **定时任务**: 实现自动定时同步功能