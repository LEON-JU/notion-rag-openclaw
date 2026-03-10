#!/usr/bin/env python3
"""
API 服务启动脚本
"""
import sys
import uvicorn
from pathlib import Path

# 添加 src 目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from config import Config

if __name__ == "__main__":
    print("=" * 50)
    print("🚀 启动 Notion RAG API 服务")
    print("=" * 50)
    Config.print_config()

    uvicorn.run(
        "api:app",
        host=Config.API_HOST,
        port=Config.API_PORT,
        reload=True
    )
