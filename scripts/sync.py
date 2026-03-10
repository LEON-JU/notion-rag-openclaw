#!/usr/bin/env python3
"""
同步脚本
命令行工具，用于同步 Notion 内容
"""
import sys
import argparse
from pathlib import Path

# 添加 src 目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from sync_service import SyncService
from config import Config


def main():
    parser = argparse.ArgumentParser(description="Notion RAG 同步工具")
    parser.add_argument("--all", action="store_true", help="同步所有页面")
    parser.add_argument("--page", type=str, help="同步指定页面 ID")
    parser.add_argument("--status", action="store_true", help="查看同步状态")
    parser.add_argument("--config", action="store_true", help="查看配置")

    args = parser.parse_args()

    # 检查配置
    if args.config:
        Config.print_config()
        print(f"\n✅ 配置验证: {'通过' if Config.validate() else '失败'}")
        return

    # 初始化服务
    print("🔧 初始化服务...")
    service = SyncService()

    # 查看状态
    if args.status:
        print("\n📊 同步状态:")
        status = service.get_status()

        print(f"\n向量库:")
        print(f"  路径: {status['vector_db']['path']}")
        print(f"  集合: {status['vector_db']['collection_name']}")
        print(f"  文档数: {status['vector_db']['document_count']}")

        print(f"\n同步:")
        print(f"  已同步页面: {len(status['sync_state']['pages'])}")

        if status['sync_state']['pages']:
            print(f"\n页面列表:")
            for page_id, info in status['sync_state']['pages'].items():
                print(f"  - {info['title']} ({info['chunk_count']} 块)")

        return

    # 同步指定页面
    if args.page:
        print(f"🔄 同步页面: {args.page}")
        chunks = service.sync_page(args.page)
        print(f"\n✅ 同步完成: {chunks} 个块")
        return

    # 同步所有页面
    if args.all:
        service.sync_all()
        return

    # 默认显示帮助
    parser.print_help()


if __name__ == "__main__":
    main()
