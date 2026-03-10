---
name: notion-rag
version: 1.0.0
description: "Intelligent semantic search system for Notion knowledge base using RAG architecture"
homepage: /home/jya/.openclaw/workspace/data/notion-rag
metadata: {"clawdbot":{"emoji":"🔍","category":"knowledge"}}
---

# Notion RAG 🔍

A RAG-based intelligent retrieval system for your Notion knowledge base. Supports natural language semantic search to quickly find relevant content.

## Project Overview

**Location:** `/home/jya/.openclaw/workspace/data/notion-rag`

**Tech Stack:**
- Python 3.11+ with FastAPI
- SiliconFlow API for text vectorization (BAAI/bge-m3 model)
- ChromaDB for local vector storage
- Notion API for content retrieval

## Key Features

- **Semantic Search:** Vector-based intelligent retrieval using cosine similarity
- **Incremental Sync:** Only sync changed Notion content (hash-based)
- **Smart Chunking:** Intelligently splits text by paragraphs (500 tokens, 50 overlap)
- **Local Deployment:** All data stored locally
- **Fast Response:** Millisecond-level local vector search

## Quick Start

### 1. Check Configuration

```bash
cd /home/jya/.openclaw/workspace/data/notion-rag
cat .env
```

Required environment variables:
- `NOTION_INTEGRATION_TOKEN`: Your Notion integration token
- `SILICONFLOW_API_KEY`: Your SiliconFlow API key
- `VECTOR_DB_PATH`: Local vector database path (default: `./vector_db/chroma_db`)
- `API_PORT`: Service port (default: 8000)

### 2. Start Service

```bash
cd /home/jya/.openclaw/workspace/data/notion-rag
source venv/bin/activate
python -m uvicorn src.api:app --host 0.0.0.0 --port 8000 --reload
```

### 3. Verify Health

```bash
curl http://localhost:8000/api/health
```

## Usage Patterns

### 🔍 Semantic Search

Search Notion content using natural language:

```bash
curl -X POST http://localhost:8000/api/search \
  -H "Content-Type: application/json" \
  -d '{
    "query": "保险产品的金融属性",
    "top_k": 5
  }'
```

**Response structure:**
```json
{
  "results": [
    {
      "id": "page-id_chunk-index",
      "text": "Relevant content snippet...",
      "metadata": {
        "page_title": "Page Name",
        "page_url": "https://notion.so/page-id",
        "page_id": "page-id",
        "chunk_index": 0
      },
      "score": 0.65
    }
  ]
}
```

Use the `page_url` to navigate directly to the source in Notion.

### 🔄 Sync Notion Content

Trigger manual sync:

```bash
curl -X POST http://localhost:8000/api/sync
```

The sync service:
- Fetches all pages from Notion
- Compares content hashes to detect changes
- Only reprocesses changed pages
- Updates vector database incrementally

### 📊 Check Status

View sync state and vector database info:

```bash
curl http://localhost:8000/api/status | python3 -m json.tool
```

### 🗑️ Clear Database

Reset vector database (use with caution):

```bash
curl -X POST http://localhost:8000/api/clear
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | Service information |
| `GET` | `/api/health` | Health check |
| `GET` | `/api/status` | System status (sync state, DB stats) |
| `POST` | `/api/search` | Semantic search |
| `POST` | `/api/sync` | Manual sync trigger |
| `POST` | `/api/clear` | Clear vector database |

## Integration Examples

### Example 1: Quick Lookup

```python
import requests

def search_notion(query, top_k=3):
    response = requests.post(
        "http://localhost:8000/api/search",
        json={"query": query, "top_k": top_k}
    )
    return response.json()["results"]

results = search_notion("项目进度报告")
for r in results:
    print(f"{r['metadata']['page_title']}: {r['text'][:100]}...")
```

### Example 2: Periodic Sync

Add to crontab for automatic sync every hour:

```bash
0 * * * * curl -X POST http://localhost:8000/api/sync
```

### Example 3: Combined Search + Link

```bash
# Search and open top result in browser
curl -s -X POST http://localhost:8000/api/search \
  -H "Content-Type: application/json" \
  -d '{"query":"meeting notes", "top_k":1}' | \
  jq -r '.results[0].metadata.page_url' | \
  xargs xdg-open
```

## System Architecture

```
User Query
    ↓
Vectorize (SiliconFlow API)
    ↓
Vector Similarity Search (ChromaDB)
    ↓
Return relevant content snippets
```

**Data Flow (Sync):**
```
Notion Pages
    ↓ Notion API
Plain Text Content
    ↓ TextChunker (500 tokens/chunk with 50 overlap)
Text Chunks
    ↓ EmbeddingClient (SiliconFlow API)
1024-dimensional Vectors
    ↓ ChromaDB
Local Persistent Storage
```

## Configuration Notes

### Notion Integration Setup

1. Visit https://www.notion.so/my-integrations
2. Create new integration
3. Copy "Internal Integration Token" to `.env`
4. Add integration to page "Connections"

### SiliconFlow API

1. Register at https://siliconflow.cn
2. Create API key
3. Configure in `.env`

**Model:** `Pro/BAAI/bge-m3` (Chinese-optimized embedding)
**Vector Dimensions:** 1024

## Performance Metrics

- **Query Response:** <1s (local vector search)
- **Vector Dimensions:** 1024
- **Concurrent Requests:** 10+ QPS
- **Storage:** ~1MB per 1000 document chunks

## Testing

```bash
cd /home/jya/.openclaw/workspace/data/notion-rag
source venv/bin/activate

# System test
python scripts/test_system.py

# Notion integration test
python scripts/test_notion.py
```

## Important Notes

1. **API Rate Limits:** SiliconFlow and Notion API have usage limits
2. **Storage Space:** Monitor vector database disk usage
3. **Network Dependency:** Requires stable internet for API access
4. **Sync Frequency:** Avoid excessive syncs to control API costs
5. **Hash-based Sync:** Uses content hash for incremental updates

## Project Structure

```
notion-rag/
├── src/
│   ├── config.py          # Configuration management
│   ├── notion_client.py    # Notion API client
│   ├── text_chunker.py    # Text chunking
│   ├── embedding.py       # Vectorization
│   ├── vector_store.py    # Vector database
│   ├── sync_service.py    # Sync service
│   └── api.py            # FastAPI service
├── scripts/
│   ├── test_system.py     # System tests
│   └── test_notion.py    # Notion tests
├── vector_db/             # Vector database data
├── logs/                  # Log files
├── venv/                  # Python virtual environment
├── .env                   # Environment variables
├── requirements.txt       # Python dependencies
├── README.md             # Usage guide
└── ARCHITECTURE.md       # Architecture details
```

## Common Tasks

**Search for specific topics:**
```bash
curl -X POST http://localhost:8000/api/search \
  -H "Content-Type: application/json" \
  -d '{"query":"[your topic]", "top_k":5}'
```

**Check if service is running:**
```bash
ps aux | grep uvicorn | grep notion-rag
```

**View logs:**
```bash
tail -f /home/jya/.openclaw/workspace/data/notion-rag/logs/*.log
```

**Force full re-sync:**
```bash
# Clear DB and re-sync
curl -X POST http://localhost:8000/api/clear
curl -X POST http://localhost:8000/api/sync
```
