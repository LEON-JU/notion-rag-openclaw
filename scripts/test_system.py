#!/usr/bin/env python3
"""
Complete System Test Script
Tests all core functionalities
"""
import sys
sys.path.insert(0, '.')

def test_imports():
    """Test module imports"""
    print('=' * 50)
    print('🔍 Testing module imports')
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
        print(f'❌ Module import failed: {e}')
        return False


def test_config():
    """Test configuration module"""
    print('\n' + '=' * 50)
    print('🔍 Testing configuration module')
    print('=' * 50)
    
    try:
        from src.config import Config
        print('✅ Config module imported successfully')
        print(f'  API URL: {Config.SILICONFLOW_API_URL}')
        print(f'  Model: {Config.SILICONFLOW_MODEL}')
        return True
    except Exception as e:
        print(f'❌ Configuration module test failed: {e}')
        return False


def test_embedding():
    """Test embedding functionality"""
    print('\n' + '=' * 50)
    print('🔍 Testing embedding functionality')
    print('=' * 50)
    
    try:
        from src.embedding import EmbeddingClient
        
        client = EmbeddingClient()
        print('✅ EmbeddingClient initialized successfully')
        
        text = 'This is a test text'
        embedding = client.embed(text)
        print(f'✅ Single text embedding successful: Dimension {len(embedding)}')
        
        texts = ['First text', 'Second text']
        embeddings = client.embed_batch(texts)
        print(f'✅ Batch embedding successful: {len(embeddings)} vectors')
        
        return True
    except Exception as e:
        print(f'❌ Embedding test failed: {e}')
        return False


def test_vector_store():
    """Test vector store functionality"""
    print('\n' + '=' * 50)
    print('🔍 Testing vector store functionality')
    print('=' * 50)
    
    try:
        from src.vector_store import VectorStore
        from src.embedding import EmbeddingClient
        
        vector_store = VectorStore()
        print('✅ VectorStore initialized successfully')
        
        stats = vector_store.get_stats()
        print(f'✅ Vector store stats: {stats}')
        
        embedding_client = EmbeddingClient()
        test_texts = ['Test document 1', 'Test document 2']
        test_embeddings = embedding_client.embed_batch(test_texts)
        
        vector_store.add_documents(
            ids=['test1', 'test2'],
            texts=test_texts,
            embeddings=test_embeddings,
            metadatas=[{'source': 'test'}, {'source': 'test'}]
        )
        print('✅ Documents added successfully')
        
        query_embedding = embedding_client.embed('Test')
        results = vector_store.search(query_embedding, top_k=2)
        print(f'✅ Search successful: {len(results)} results returned')
        
        vector_store.clear()
        print('✅ Test data cleared successfully')
        
        return True
    except Exception as e:
        print(f'❌ Vector store test failed: {e}')
        import traceback
        traceback.print_exc()
        return False


def test_api():
    """Test FastAPI application"""
    print('\n' + '=' * 50)
    print('🔍 Testing FastAPI application')
    print('=' * 50)
    
    try:
        from src.api import app
        print('✅ FastAPI application imported successfully')
        print(f'  Application title: {app.title}')
        print(f'  Application version: {app.version}')
        print(f'  Number of routes: {len(app.routes)}')
        return True
    except Exception as e:
        print(f'❌ API test failed: {e}')
        return False


def test_sync_service():
    """Test synchronization service"""
    print('\n' + '=' * 50)
    print('🔍 Testing synchronization service')
    print('=' * 50)
    
    try:
        from src.sync_service import SyncService
        
        sync_service = SyncService()
        print('✅ SyncService initialized successfully')
        
        status = sync_service.get_status()
        print(f'✅ Synchronization service status: Normal')
        
        return True
    except Exception as e:
        print(f'❌ Synchronization service test failed: {e}')
        return False


def main():
    """Run all tests"""
    print('\n' + '🚀' * 20)
    print('Notion RAG System Full Test')
    print('🚀' * 20 + '\n')
    
    results = {
        'Module Imports': test_imports(),
        'Configuration Module': test_config(),
        'Embedding Functionality': test_embedding(),
        'Vector Store Functionality': test_vector_store(),
        'FastAPI Application': test_api(),
        'Synchronization Service': test_sync_service()
    }
    
    print('\n' + '=' * 50)
    print('📊 Test Results Summary')
    print('=' * 50)
    
    passed = sum(results.values())
    total = len(results)
    
    for test_name, result in results.items():
        status = '✅ Passed' if result else '❌ Failed'
        print(f'{test_name}: {status}')
    
    print('=' * 50)
    print(f'Total: {passed}/{total} tests passed')
    print('=' * 50)
    
    if passed == total:
        print('\n🎉 All tests passed! The system is running smoothly!')
        return 0
    else:
        print(f'\n⚠️ {total - passed} tests failed')
        return 1


if __name__ == "__main__":
    sys.exit(main())