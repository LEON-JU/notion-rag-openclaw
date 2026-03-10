"""
测试 Notion API 连接
需要先配置 NOTION_INTEGRATION_TOKEN
"""
import sys
sys.path.insert(0, '.')

def test_notion_connection():
    """测试 Notion API 连接"""
    print('=' * 50)
    print('🔍 Notion API 连接测试')
    print('=' * 50)
    
    try:
        from src.notion_client import NotionClient
        from src.config import Config
        
        # 检查配置
        print('📋 当前配置:')
        print(f'  API URL: {Config.NOTION_API_URL}')
        print(f'  Integration Token: {"已配置" if Config.NOTION_INTEGRATION_TOKEN != "your_notion_token_here" else "❌ 未配置配置"}')
        
        if Config.NOTION_INTEGRATION_TOKEN == "your_notion_token_here":
            print('\n❌ Notion Integration Token 未配置')
            print('\n📝 配置步骤:')
            print('1. 访问 https://www.notion.so/my-integrations')
            print('2. 点击 "+ New integration"')
            print('3. 填写名称和关联的 workspace')
            print('4. 点击 "Submit" 创建 Integration')
            print('5. 复制 "Internal Integration Token"')
            print('6. 将 token 设置到 .env 文件中的 NOTION_INTEGRATION_TOKEN')
            print('\n示例:')
            print('NOTION_INTEGRATION_TOKEN=secret_xxxxxxxxxxxxxxxxx')
            return False
        
        print('\n🔗 连接 Notion API...')
        client = NotionClient()
        
        print('📄 搜索页面...')
        pages = client.search_pages()
        
        if pages:
            print(f'✅ 成功连接 Notion API!')
            print(f'📄 找到 {len(pages)} 个页面\n')
            
            for i, page in enumerate(pages[:5]):  # 只显示前5个
                title = client.get_page_title(page)
                page_id = page['id']
                url = client.get_page_url(page_id)
                print(f'  {i+1}. {title}')
                print(f'     ID: {page_id}')
                print(f'     URL: {url}')
                
                if i < 2:  # 只获取前2个页面的内容预览
                    try:
                        content = client.get_page_content(page_id)
                        preview = content[:200] + "..." if len(content) > 200 else content
                        print(f'     内容预览: {preview}')
                    except Exception as e:
                        print(f'     ⚠️ 无法获取内容: {e}')
                print()
                
            print('\n💡 提示:')
            print('- 如果没有找到页面，请检查 Integration 是否有页面访问权限')
            print('- 需要在页面设置中添加 Integration 到 "Connections"')
            return True
        else:
            print('⚠️ API 连接成功但没有找到页面')
            print('\n💡 可能的原因:')
            print('  1. Integration 没有页面访问权限')
            print('  2. Workspace 中没有页面')
            print('  3. Integration 未添加到页面的 Connections')
            print('\n📝 解决步骤:')
            print('  1. 打开 Notion 页面')
            print('  2. 点击右上角 "..."')
            print('  3. 选择 "Connections"')
            print('  4. 添加你的 Integration')
            return False
            
    except Exception as e:
        print(f'❌ Notion API 测试失败: {e}')
        import traceback
        traceback.print_exc()
        return False


def test_sync_service():
    """测试同步服务"""
    print('\n' + '=' * 50)
    print('🔍 同步服务测试')
    print('=' * 50)
    
    try:
        from src.sync_service import SyncService
        from src.config import Config
        
        if Config.NOTION_INTEGRATION_TOKEN == "your_notion_token_here":
            print('❌ Notion API 未配置，跳过同步服务测试')
            return False
        
        print('🔄 初始化同步服务...')
        sync_service = SyncService()
        print('✅ 同步服务初始化成功')
        
        print('📊 当前同步状态:')
        status = sync_service.get_status()
        print(f'  向量库文档数: {status["vector_db"]["document_count"]}')
        print(f'  已同步页面数: {len(status["sync_state"]["pages"])}')
        
        print('\n🔄 执行完整同步...')
        stats = sync_service.sync_all()
        
        print(f'\n✅ 同步完成!')
        print(f'  处理页面: {stats["processed"]}')
        print(f'  新增文档: {stats["added"]}')
        print(f'  更新文档: {stats["updated"]}')
        print(f'  跳过文档: {stats["skipped"]}')
        print(f'  错误: {stats["errors"]}')
        
        return True
        
    except Exception as e:
        print(f'❌ 同步服务测试失败: {e}')
        import traceback
        traceback.print_exc()
        return False


def main():
    """主测试函数"""
    print('\n' + '🚀' * 20)
    print('Notion RAG - Notion API 测试')
    print('🚀' * 20 + '\n')
    
    # 测试 Notion 连接
    connection_ok = test_notion_connection()
    
    if connection_ok:
        # 测试同步服务
        sync_ok = test_sync_service()
        
        if sync_ok:
            print('\n' + '=' * 50)
            print('🎉 Notion 集成测试全部通过!')
            print('=' * 50)
            print('\n📝 下一步:')
            print('  1. 启动 API 服务: python -m uvicorn src.api:app --reload')
            print('  2. 访问 API 文档: http://localhost:8000/docs')
            print('  3. 使用 /api/sync 手动同步 Notion 内容')
            print('  4. 使用 /api/search 进行语义搜索')
            return 0
        else:
            return 1
    else:
        print('\n' + '=' * 50)
        print('⚠️ 请先配置 Notion API')
        print('=' * 50)
        return 1


if __name__ == "__main__":
    sys.exit(main())