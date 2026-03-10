"""
Test Notion API Connection
You need to configure the NOTION_INTEGRATION_TOKEN first
"""
import sys
sys.path.insert(0, '.')

def test_notion_connection():
    """Test Notion API connection"""
    print('=' * 50)
    print('🔍 Notion API Connection Test')
    print('=' * 50)
    
    try:
        from src.notion_client import NotionClient
        from src.config import Config
        
        # Check configuration
        print('📋 Current configuration:')
        print(f'  API URL: {Config.NOTION_API_URL}')
        print(f'  Integration Token: {"Configured" if Config.NOTION_INTEGRATION_TOKEN != "your_notion_token_here" else "❌ Not Configured"}')
        
        if Config.NOTION_INTEGRATION_TOKEN == "your_notion_token_here":
            print('\n❌ Notion Integration Token not configured')
            print('\n📝 Configuration steps:')
            print('1. Visit https://www.notion.so/my-integrations')
            print('2. Click "+ New integration"')
            print('3. Fill in the name and associated workspace')
            print('4. Click "Submit" to create Integration')
            print('5. Copy the "Internal Integration Token"')
            print('6. Set the token in the .env file under NOTION_INTEGRATION_TOKEN')
            print('\nExample:')
            print('NOTION_INTEGRATION_TOKEN=secret_xxxxxxxxxxxxxxxxx')
            return False
        
        print('\n🔗 Connecting to Notion API...')
        client = NotionClient()
        
        print('📄 Searching pages...')
        pages = client.search_pages()
        
        if pages:
            print(f'✅ Successfully connected to Notion API!')
            print(f'📄 Found {len(pages)} pages\n')
            
            for i, page in enumerate(pages[:5]):  # Display only the first 5
                title = client.get_page_title(page)
                page_id = page['id']
                url = client.get_page_url(page_id)
                print(f'  {i+1}. {title}')
                print(f'     ID: {page_id}')
                print(f'     URL: {url}')
                
                if i < 2:  # Get content preview for the first 2 pages
                    try:
                        content = client.get_page_content(page_id)
                        preview = content[:200] + "..." if len(content) > 200 else content
                        print(f'     Content preview: {preview}')
                    except Exception as e:
                        print(f'     ⚠️ Unable to fetch content: {e}')
                print()
                
            print('\n💡 Tips:')
            print('- If no pages were found, check if the Integration has page access permissions')
            print('- The Integration needs to be added to the "Connections" in the page settings')
            return True
        else:
            print('⚠️ API connection successful but no pages found')
            print('\n💡 Possible reasons:')
            print('  1. Integration does not have page access permissions')
            print('  2. No pages in the workspace')
            print('  3. Integration not added to the page "Connections"')
            print('\n📝 Resolution steps:')
            print('  1. Open Notion page')
            print('  2. Click the "..." on the top right')
            print('  3. Choose "Connections"')
            print('  4. Add your Integration')
            return False
            
    except Exception as e:
        print(f'❌ Notion API test failed: {e}')
        import traceback
        traceback.print_exc()
        return False


def test_sync_service():
    """Test synchronization service"""
    print('\n' + '=' * 50)
    print('🔍 Synchronization Service Test')
    print('=' * 50)
    
    try:
        from src.sync_service import SyncService
        from src.config import Config
        
        if Config.NOTION_INTEGRATION_TOKEN == "your_notion_token_here":
            print('❌ Notion API not configured, skipping synchronization service test')
            return False
        
        print('🔄 Initializing synchronization service...')
        sync_service = SyncService()
        print('✅ Synchronization service initialized successfully')
        
        print('📊 Current synchronization status:')
        status = sync_service.get_status()
        print(f'  Vector database document count: {status["vector_db"]["document_count"]}')
        print(f'  Synced page count: {len(status["sync_state"]["pages"])}')
        
        print('\n🔄 Executing full synchronization...')
        stats = sync_service.sync_all()
        
        print(f'\n✅ Synchronization complete!')
        print(f'  Processed pages: {stats["processed"]}')
        print(f'  New documents: {stats["added"]}')
        print(f'  Updated documents: {stats["updated"]}')
        print(f'  Skipped documents: {stats["skipped"]}')
        print(f'  Errors: {stats["errors"]}')
        
        return True
        
    except Exception as e:
        print(f'❌ Synchronization service test failed: {e}')
        import traceback
        traceback.print_exc()
        return False


def main():
    """Main test function"""
    print('\n' + '🚀' * 20)
    print('Notion RAG - Notion API Test')
    print('🚀' * 20 + '\n')
    
    # Test Notion connection
    connection_ok = test_notion_connection()
    
    if connection_ok:
        # Test synchronization service
        sync_ok = test_sync_service()
        
        if sync_ok:
            print('\n' + '=' * 50)
            print('🎉 All Notion integration tests passed!')
            print('=' * 50)
            print('\n📝 Next steps:')
            print('  1. Start the API service: python -m uvicorn src.api:app --reload')
            print('  2. Access the API documentation: http://localhost:8000/docs')
            print('  3. Use /api/sync to manually sync Notion content')
            print('  4. Use /api/search for semantic search')
            return 0
        else:
            return 1
    else:
        print('\n' + '=' * 50)
        print('⚠️ Please configure Notion API first')
        print('=' * 50)
        return 1


if __name__ == "__main__":
    sys.exit(main())