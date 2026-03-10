#!/usr/bin/env python3
"""
Synchronization Script
Command-line tool for syncing Notion content
"""
import sys
import argparse
from pathlib import Path

# Add the src directory to the path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from sync_service import SyncService
from config import Config


def main():
    parser = argparse.ArgumentParser(description="Notion RAG Sync Tool")
    parser.add_argument("--all", action="store_true", help="Sync all pages")
    parser.add_argument("--page", type=str, help="Sync a specific page ID")
    parser.add_argument("--status", action="store_true", help="View sync status")
    parser.add_argument("--config", action="store_true", help="View configuration")

    args = parser.parse_args()

    # Check configuration
    if args.config:
        Config.print_config()
        print(f"\n✅ Configuration validation: {'Passed' if Config.validate() else 'Failed'}")
        return

    # Initialize service
    print("🔧 Initializing service...")
    service = SyncService()

    # View status
    if args.status:
        print("\n📊 Sync status:")
        status = service.get_status()

        print(f"\nVector database:")
        print(f"  Path: {status['vector_db']['path']}")
        print(f"  Collection: {status['vector_db']['collection_name']}")
        print(f"  Document count: {status['vector_db']['document_count']}")

        print(f"\nSync:")
        print(f"  Synced pages: {len(status['sync_state']['pages'])}")

        if status['sync_state']['pages']:
            print(f"\nPage list:")
            for page_id, info in status['sync_state']['pages'].items():
                print(f"  - {info['title']} ({info['chunk_count']} chunks)")

        return

    # Sync a specific page
    if args.page:
        print(f"🔄 Syncing page: {args.page}")
        chunks = service.sync_page(args.page)
        print(f"\n✅ Sync complete: {chunks} chunks")
        return

    # Sync all pages
    if args.all:
        service.sync_all()
        return

    # Default show help
    parser.print_help()


if __name__ == "__main__":
    main()