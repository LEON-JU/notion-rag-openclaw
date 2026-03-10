"""
Configuration Management Module
Loads .env and YAML configuration files
"""
import os
import yaml
from pathlib import Path
from dotenv import load_dotenv
from typing import Dict, Any

# Load .env file
ENV_PATH = Path(__file__).parent.parent / ".env"
load_dotenv(ENV_PATH)


class Config:
    """Configuration class"""

    # SiliconFlow API configuration
    SILICONFLOW_API_KEY = os.getenv("SILICONFLOW_API_KEY", "")
    SILICONFLOW_API_URL = os.getenv("SILICONFLOW_API_URL", "https://api.siliconflow.cn/v1")
    SILICONFLOW_MODEL = os.getenv("SILICONFLOW_MODEL", "Pro/BAAI/bge-m3")

    # Notion configuration
    NOTION_INTEGRATION_TOKEN = os.getenv("NOTION_INTEGRATION_TOKEN", "")
    NOTION_API_URL = os.getenv("NOTION_API_URL", "https://api.notion.com/v1")

    # Vector store configuration
    VECTOR_DB_PATH = os.getenv("VECTOR_DB_PATH", str(Path(__file__).parent.parent / "vector_db" / "chroma_db"))
    COLLECTION_NAME = os.getenv("COLLECTION_NAME", "notion_knowledge")

    # Synchronization configuration
    CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "700"))  # tokens
    CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "100"))

    # API configuration
    API_HOST = os.getenv("API_HOST", "0.0.0.0")
    API_PORT = int(os.getenv("API_PORT", "8000"))

    @classmethod
    def load_yaml(cls, yaml_path: str) -> Dict[str, Any]:
        """Load YAML configuration file"""
        with open(yaml_path, "r", encoding="utf-8") as f:
            return yaml.safe_load(f)

    @classmethod
    def validate(cls) -> bool:
        """Validate required configuration items"""
        if not cls.SILICONFLOW_API_KEY:
            print("⚠️ Warning: SILICONFLOW_API_KEY is not set")
            return False
        if not cls.NOTION_INTEGRATION_TOKEN:
            print("⚠️ Warning: NOTION_INTEGRATION_TOKEN is not set")
            return False
        return True

    @classmethod
    def print_config(cls):
        """Print current configuration"""
        print("=" * 50)
        print("📋 Current Configuration")
        print("=" * 50)
        print(f"SiliconFlow API URL: {cls.SILICONFLOW_API_URL}")
        print(f"SiliconFlow Model: {cls.SILICONFLOW_MODEL}")
        print(f"SiliconFlow API Key: {'***' + cls.SILICONFLOW_API_KEY[-4:] if cls.SILICONFLOW_API_KEY else 'Not Set'}")
        print(f"Vector DB Path: {cls.VECTOR_DB_PATH}")
        print(f"Collection Name: {cls.COLLECTION_NAME}")
        print(f"Chunk Size: {cls.CHUNK_SIZE} tokens")
        print(f"Chunk Overlap: {cls.CHUNK_OVERLAP} tokens")
        print(f"API Address: {cls.API_HOST}:{cls.API_PORT}")
        print("=" * 50)


if __name__ == "__main__":
    Config.print_config()
    print(f"\n✅ Configuration validation: {'Passed' if Config.validate() else 'Failed'}")