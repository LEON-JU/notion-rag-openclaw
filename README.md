# Notion RAG - 智能语义搜索系统

基于 RAG (Retrieval-Augmented Generation) 架构的 Notion 知识库智能检索系统，支持自然语言语义搜索，让你能够快速找到相关内容。

---

## 🚀 快速开始

### 1. 安装依赖

```bash
# 激活虚拟环境
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt
```

### 2. 配置环境变量

编辑 `.env` 文件，配置必要的 API 密钥：

```env
# Notion 配置
NOTION_INTEGRATION_TOKEN=ntn_你的notion_token_here
NOTION_API_BASE=https://api.notion.com/v1

# 硅基流动配置（向量化 API）
SILICONFLOW_API_KEY=sk-你的siliconflow_key_here
SILICONFLOW_BASE_URL=https://api.siliconflow.cn/v1
SILICONFLOW_MODEL=Pro/BAAI/bge-m3

# 向量库配置
VECTOR_DB_TYPE=chroma
VECTOR_DB_PATH=./vector_db/chroma_db
COLLECTION_NAME=notion_knowledge

# 同步配置
CHUNK_SIZE=500
CHUNK_OVERLAP=50
SYNC_INTERVAL=3600

# API 服务配置
API_HOST=0.0.0.0
API_PORT=8000
```

### 3. 启动服务

```bash
# 启动 API 服务
source venv/bin/activate
python -m uvicorn src.api:app --host 0.0.0.0 --port 8000 --reload
```

服务启动后访问:
- **API 文档**: http://localhost:8000/docs
- **服务状态**: http://localhost:8000/api/health

---

## 📖 使用指南

### 🔍 语义搜索

使用自然语言搜索你的 Notion 内容：

```bash
curl -X POST http://localhost:8000/api/search \
  -H "Content-Type: application/json" \
  -d '{
    "query": "保险产品的金融属性",
    "top_k": 5
  }'
```

**响应示例**:
```json
{
  "results": [
    {
      "id": "31e33776-d949-8041-b24b-deb02e2d4250_0",
      "text": "从经济学与金融学角度看，保险的\"产品\"不是一张合同文本...",
      "metadata": {
        "page_title": "无标题",
        "page_url": "https://notion.so/31e33776d49...",
        "page_id": "31e33776-d949-8041-b24b-deb02e2d4250",
        "chunk_index": 0
      },
      "score": 0.65
    }
  ]
}
```

### 🔄 同步 Notion 内容

手动触发 Notion 内容同步：

```bash
curl -X POST http://localhost:8000/api/sync
```

### 📊 查看系统状态

检查同步状态和向量库信息：

```bash
curl http://localhost:8000/api/status | python3 -m json.tool
```

---

## 🛠️ API 端点

| 方法 | 端点 | 说明 |
|------|------|------|
| `GET` | `/` | 服务信息 |
| `GET` | `/api/health` | 健康检查 |
| `GET` | `/api/status` | 系统状态 |
| `POST` | `/api/search` | 语义搜索 |
| `POST` | `/api/sync` | 手动同步 Notion |
| `POST` | `/api/clear` | 清空向量库 |

### 语义搜索 API

**请求**:
```json
{
  "query": "搜索查询",
  "top_k": 5,
  "filters": {
    "page_id": "optional_page_id"
  }
}
```

**响应**:
```json
{
  "results": [
    {
      "id": "文档ID",
      "text": "相关内容片段",
      "metadata": {
        "page_title": "页面标题",
        "page_url": "Notion页面链接",
        "page_id": "页面ID",
        "chunk_index": 0
      },
      "score": 0.85
    }
  ]
}
```

---

## 🧪 测试

### 运行系统测试

```bash
source venv/bin/activate
python scripts/test_system.py
```

### 测试 Notion 集成

```bash
source venv/bin/activate
python scripts/test_notion.py
```

---

## 📋 配置说明

### Notion Integration 设置

1. 访问 https://www.notion.so/my-integrations
2. 点击 "+ New integration" 创建集成
3. 复制 "Internal Integration Token"
4. 在 Notion 页面设置中添加集成到 "Connections"

### 硅基流动 API

1. 访问 https://siliconflow.cn 注册账号
2. 创建 API Key
3. 配置到 `.env` 文件中

---

## 🏗️ 系统架构

### 核心组件

1. **Notion 客户端**: 连接 Notion API，获取页面内容
2. **文本分块器**: 智能分割文本，保持语义完整性
3. **向量化服务**: 使用硅基流动 API 生成文本向量
4. **向量数据库**: ChromaDB 本地向量存储
5. **同步服务**: 增量同步 Notion 内容到向量库
6. **FastAPI 服务**: 提供 HTTP API 接口

### 工作流程

```
用户查询
  ↓
向量化 (硅基流动 API)
  ↓
向量相似度检索 (ChromaDB)
  ↓
返回相关内容片段
```

详细架构说明请查看 [ARCHITECTURE.md](ARCHITECTURE.md)

---

## 💡 特性

- ✅ **语义搜索**: 基于向量相似度的智能检索
- ✅ **增量同步**: 只同步变化的 Notion 内容
- ✅ **智能分块**: 按段落和 token 智能分割文本
- ✅ **容错机制**: API 调用失败自动重试
- ✅ **本地部署**: 所有数据存储在本地，安全可靠
- ✅ **快速响应**: 本地向量检索，毫秒级响应

---

## 📊 性能指标

- **查询响应**: <1s (本地向量库)
- **向量维度**: 1024
- **并发支持**: 10+ QPS
- **存储空间**: 约 1MB / 1000 个文档块

---

## 🔧 开发

### 项目结构

```
notion-rag/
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
├── logs/                   # 日志
├── venv/                   # Python 虚拟环境
├── .env                    # 环境变量
├── requirements.txt         # Python 依赖
├── ARCHITECTURE.md         # 架构文档
└── README.md              # 使用说明
```

### 添加新功能

1. 在 `src/` 目录下创建新模块
2. 在 `src/api.py` 中添加新的 API 端点
3. 运行测试验证功能

---

## ⚠️ 注意事项

1. **API 限制**: 硅基流动和 Notion API 都有调用限制
2. **存储空间**: 监控向量数据库的磁盘使用
3. **网络连接**: 需要稳定的网络访问 API 服务
4. **同步频率**: 避免过于频繁的同步

---

## 🚀 未来优化

- [ ] 定时自动同步
- [ ] 多语言支持
- [ ] 搜索结果重排序
- [ ] 用户反馈学习
- [ ] 多模态检索（图片、表格）

---

## 📄 许可证

MIT License

---

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

---

## 📞 支持

如有问题或建议，请通过以下方式联系：

- 提交 Issue
- 发送邮件

---

**享受智能的 Notion 知识检索体验！** 🎉