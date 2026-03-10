#!/usr/bin/env python3
"""
完整的系统测试脚本
测试所有核心功能
"""
import sys
sys.path.insert(0, '.')

def test_imports():
    """测试模块导入"""
    print('=' * 50)
    print('🔍 测试模块导入')
    print('=' * 50)
    
    try:
        import fastapi
        print(f'✅ FastAPI: {fastapi.__version__}')
        
        import chromadb
        print(f'✅ ChromaDB: {chromadb.__version__}')
        
        import openai
        print(f'✅ OpenAI: {openai.__version__}')
        
        import numpy as np
        print(f'✅ NumPy: {np.__version__}')
        
        import pydantic
        print(f'✅ Pydantic: {pydantic.__version__}')
        
        return True
    except Exception as e:
        print(f'❌ 模块导入失败: {e}')
        return False


def test_config():
    """测试配置模块"""
    print('\n' + '=' * 50)
    print('🔍 测试配置模块')
    print('=' * 50)
    
    try:
        from src.config import Config
        print('✅ Config 模块导入成功')
        print(f'  API URL: {Config.SILICONFLOW_API_URL}')
        print(f'  模型: {Config.SILICONFLOW_MODEL}')
        return True
    except Exception as e:
        print(f'❌ 配置模块测试失败: {e}')
        return False


def test_embedding():
    """测试向量化功能"""
    print('\n' + '=' * 50)
    print('🔍 测试向量化功能')
    print('=' * 50)
    
    try:
        from src.embedding import EmbeddingClient
        
        client = EmbeddingClient()
        print('✅ EmbeddingClient 初始化成功')
        
        text = '这是一个测试文本'
        embedding = client.embed(text)
        print(f'✅ 单文本向量化成功: 维度 {len(embedding)}')
        
        texts = ['第一个文本', '第二个文本']
        embeddings = client.embed_batch(texts)
        print(f'✅ 批量向量化成功: {len(embeddings)} 个向量')
        
        return True
    except Exception as e:
        print(f'❌ 向量化测试失败: {e}')
        return False


def test_vector_store():
    """测试向量库功能"""
    print('\n' + '=' * 50)
    print('🔍 测试向量库功能')
    print('=' * 50)
    
    try:
        from src.vector_store import VectorStore
        from src.embedding import EmbeddingClient
        
        vector_store = VectorStore()
        print('✅ VectorStore 初始化成功')
        
        stats = vector_store.get_stats()
        print(f'✅ 向量库统计: {stats}')
        
        embedding_client = EmbeddingClient()
        test_texts = ['测试文档1', '测试文档2']
        test_embeddings = embedding_client.embed_batch(test_texts)
        
        vector_store.add_documents(
            ids=['test1', 'test2'],
            texts=test_texts,
            embeddings=test_embeddings,
            metadatas=[{'source': 'test'}, {'source': 'test'}]
        )
        print('✅ 添加文档成功')
        
        query_embedding = embedding_client.embed('测试')
        results = vector_store.search(query_embedding, top_k=2)
        print(f'✅ 搜索成功: 返回 {len(results)} 个结果')
        
        vector_store.clear()
        print('✅ 清空测试数据成功')
        
        return True
    except Exception as e:
        print(f'❌ 向量库测试失败: {e}')
        import traceback
        traceback.print_exc()
        return False


def test_api():
    """测试 FastAPI 应用"""
    print('\n' + '=' * 50)
    print('🔍 测试 FastAPI 应用')
    print('=' * 50)
    
    try:
        from src.api import app
        print('✅ FastAPI 应用导入成功')
        print(f'  应用标题: {app.title}')
        print(f'  应用版本: {app.version}')
        print(f'  路由数量: {len(app.routes)}')
        return True
    except Exception as e:
        print(f'❌ API 测试失败: {e}')
        return False


def test_sync_service():
    """测试同步服务"""
    print('\n' + '=' * 50)
    print('🔍 测试同步服务')
    print('=' * 50)
    
    try:
        from src.sync_service import SyncService
        
        sync_service = SyncService()
        print('✅ SyncService 初始化成功')
        
        status = sync_service.get_status()
        print(f'✅ 同步服务状态: 正常')
        
        return True
    except Exception as e:
        print(f'❌ 同步服务测试失败: {e}')
        return False


def main():
    """运行所有测试"""
    print('\n' + '🚀' * 20)
    print('Notion RAG 系统完整测试')
    print('🚀' * 20 + '\n')
    
    results = {
        '模块导入': test_imports(),
        '配置模块': test_config(),
        '向量化功能': test_embedding(),
        '向量库功能': test_vector_store(),
        'FastAPI 应用': test_api(),
        '同步服务': test_sync_service()
    }
    
    print('\n' + '=' * 50)
    print('📊 测试结果汇总')
    print('=' * 50)
    
    passed = sum(results.values())
    total = len(results)
    
    for test_name, result in results.items():
        status = '✅ 通过' if result else '❌ 失败'
        print(f'{test_name}: {status}')
    
    print('=' * 50)
    print(f'总计: {passed}/{total} 测试通过')
    print('=' * 50)
    
    if passed == total:
        print('\n🎉 所有测试通过！系统运行正常！')
        return 0
    else:
        print(f'\n⚠️  {total - passed} 个测试失败')
        return 1


if __name__ == "__main__":
    sys.exit(main())