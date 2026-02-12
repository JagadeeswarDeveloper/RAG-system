"""
Test script to verify RAG system components
Run: python test_rag.py
"""

import os
import sys
from pathlib import Path

def test_imports():
    """Test if all required modules can be imported"""
    print("=" * 50)
    print("Testing Imports")
    print("=" * 50)
    
    modules = [
        'flask',
        'flask_cors',
        'requests',
        'pymupdf',
        'chromadb',
        'sentence_transformers',
        'rank_bm25',
        'numpy'
    ]
    
    success = 0
    failed = 0
    
    for module in modules:
        try:
            __import__(module)
            print(f"✓ {module}")
            success += 1
        except ImportError as e:
            print(f"✗ {module}: {e}")
            failed += 1
    
    print(f"\nResult: {success}/{len(modules)} imports successful")
    return failed == 0


def test_directories():
    """Test if required directories exist"""
    print("\n" + "=" * 50)
    print("Testing Directories")
    print("=" * 50)
    
    dirs = ['uploads', 'chroma_db', 'templates', 'static']
    
    for dir_name in dirs:
        if os.path.exists(dir_name):
            print(f"✓ {dir_name}/ exists")
        else:
            print(f"✗ {dir_name}/ missing")
            os.makedirs(dir_name, exist_ok=True)
            print(f"  → Created {dir_name}/")


def test_files():
    """Test if required files exist"""
    print("\n" + "=" * 50)
    print("Testing Files")
    print("=" * 50)
    
    files = [
        'app.py',
        'rag_pipeline.py',
        'document_loader.py',
        'chunking.py',
        'embedding_manager.py',
        'reranker.py',
        'ollama_client.py',
        'templates/index.html',
        'static/style.css',
        'static/app.js',
        'requirements.txt'
    ]
    
    success = 0
    for file_name in files:
        if os.path.exists(file_name):
            print(f"✓ {file_name}")
            success += 1
        else:
            print(f"✗ {file_name} missing")
    
    print(f"\nResult: {success}/{len(files)} files present")


def test_ollama():
    """Test Ollama connection"""
    print("\n" + "=" * 50)
    print("Testing Ollama Connection")
    print("=" * 50)
    
    try:
        import requests
        response = requests.get('http://localhost:11434/api/tags', timeout=5)
        
        if response.status_code == 200:
            print("✓ Ollama is running")
            
            data = response.json()
            models = data.get('models', [])
            
            if models:
                print(f"✓ Found {len(models)} model(s):")
                for model in models:
                    name = model.get('name', 'unknown')
                    size = model.get('size', 0)
                    size_gb = size / (1024**3)
                    print(f"  • {name} ({size_gb:.2f}GB)")
            else:
                print("✗ No models found")
                print("  → Run: ollama pull mistral")
        else:
            print(f"✗ Ollama returned status {response.status_code}")
    
    except requests.exceptions.ConnectionError:
        print("✗ Cannot connect to Ollama at http://localhost:11434")
        print("  → Make sure Ollama is running: ollama serve")
    except Exception as e:
        print(f"✗ Error testing Ollama: {e}")


def test_components():
    """Test RAG components"""
    print("\n" + "=" * 50)
    print("Testing RAG Components")
    print("=" * 50)
    
    try:
        # Test DocumentLoader
        from document_loader import DocumentLoader
        print("✓ DocumentLoader imported")
        
        # Test Chunker
        from chunking import TextChunker
        print("✓ TextChunker imported")
        
        # Test Embeddings
        from embedding_manager import EmbeddingManager, VectorStore
        print("✓ EmbeddingManager imported")
        print("✓ VectorStore imported")
        
        # Test Reranker
        from reranker import Reranker
        print("✓ Reranker imported")
        
        # Test OllamaClient
        from ollama_client import OllamaClient
        print("✓ OllamaClient imported")
        
        # Test RAGPipeline
        from rag_pipeline import RAGPipeline
        print("✓ RAGPipeline imported")
        
        # Test simple operations
        text = "This is a test. It has multiple sentences. And paragraphs."
        chunks = TextChunker.chunk_by_size(text, chunk_size=20, overlap=5)
        print(f"✓ Chunking works: {len(chunks)} chunks created")
        
        print("\nAll components imported successfully!")
        return True
    
    except Exception as e:
        print(f"✗ Error testing components: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run all tests"""
    print("\n")
    print("╔════════════════════════════════════════════════════╗")
    print("║     RAG System Component Tests                    ║")
    print("╚════════════════════════════════════════════════════╝")
    
    # Run tests
    imports_ok = test_imports()
    test_directories()
    test_files()
    test_ollama()
    components_ok = test_components()
    
    # Summary
    print("\n" + "=" * 50)
    print("Test Summary")
    print("=" * 50)
    
    if imports_ok and components_ok:
        print("\n✓ All tests passed!")
        print("\nYou can now run the application:")
        print("  python app.py")
        print("\nThen open: http://localhost:5000")
    else:
        print("\n✗ Some tests failed")
        print("\nPlease install missing dependencies:")
        print("  pip install -r requirements.txt")
        sys.exit(1)


if __name__ == '__main__':
    main()
