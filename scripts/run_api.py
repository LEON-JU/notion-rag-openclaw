#!/usr/bin/env python3
"""
API Service Startup Script
"""
import sys
import uvicorn
from pathlib import Path

# Add the src directory to the path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from config import Config

if __name__ == "__main__":
    print("=" * 50)
    print("🚀 Starting Notion RAG API Service")
    print("=" * 50)
    Config.print_config()

    uvicorn.run(
        "api:app",
        host=Config.API_HOST,
        port=Config.API_PORT,
        reload=True
    )