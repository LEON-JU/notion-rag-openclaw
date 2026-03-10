"""
配置管理模块
加载 .env 和 YAML 配置文件
"""
import os
import yaml
from pathlib import Path
from dotenv import load_dotenv
from typing import Dict, Any

# 加载 .env 文件
ENV_PATH = Path(__file__).parent.parent / ".env"
load_dotenv(ENV_PATH)


class Config:
    """配置类"""

    # 硅基流动 API 配置
    SILICONFLOW_API_KEY = os.getenv("SILICONFLOW_API_KEY", "")
    SILICONFLOW_API_URL = os.getenv("SILICONFLOW_API_URL", "https://api.siliconflow.cn/v1")
    SILICONFLOW_MODEL = os.getenv("SILICONFLOW_MODEL", "Pro/BAAI/bge-m3")

    # Notion 配置
    NOTION_INTEGRATION_TOKEN = os.getenv("NOTION_INTEGRATION_TOKEN", "")
    NOTION_API_URL = os.getenv("NOTION_API_URL", "https://api.notion.com/v1")

    # 向量库配置
    VECTOR_DB_PATH = os.getenv("VECTOR_DB_PATH", str(Path(__file__).parent.parent / "vector_db" / "chroma_db"))
    COLLECTION_NAME = os.getenv("COLLECTION_NAME", "notion_knowledge")

    # 同步配置
    CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "700"))  # tokens
    CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "100"))

    # API 配置
    API_HOST = os.getenv("API_HOST", "0.0.0.0")
    API_PORT = int(os.getenv("API_PORT", "8000"))

    @classmethod
    def load_yaml(cls, yaml_path: str) -> Dict[str, Any]:
        """加载 YAML 配置文件"""
        with open(yaml_path, "r", encoding="utf-8") as f:
            return yaml.safe_load(f)

    @classmethod
    def validate(cls) -> bool:
        """验证必需的配置项"""
        if not cls.SILICONFLOW_API_KEY:
            print("⚠️  警告: SILICONFLOW_API_KEY 未设置")
            return False
        if not cls.NOTION_INTEGRATION_TOKEN:
            print("⚠️  警告: NOTION_INTEGRATION_TOKEN 未设置")
            return False
        return True

    @classmethod
    def print_config(cls):
        """打印当前配置"""
        print("=" * 50)
        print("📋 当前配置")
        print("=" * 50)
        print(f"硅基流动 API URL: {cls.SILICONFLOW_API_URL}")
        print(f"硅基流动模型: {cls.SILICONFLOW_MODEL}")
        print(f"硅基流动 API Key: {'***' + cls.SILICONFLOW_API_KEY[-4:] if cls.SILICONFLOW_API_KEY else '未设置'}")
        print(f"向量库路径: {cls.VECTOR_DB_PATH}")
        print(f"集合名称: {cls.COLLECTION_NAME}")
        print(f"分块大小: {cls.CHUNK_SIZE} tokens")
        print(f"分块重叠: {cls.CHUNK_OVERLAP} tokens")
        print(f"API 地址: {cls.API_HOST}:{cls.API_PORT}")
        print("=" * 50)


if __name__ == "__main__":
    Config.print_config()
    print(f"\n✅ 配置验证: {'通过' if Config.validate() else '失败'}")
