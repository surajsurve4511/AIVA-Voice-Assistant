#!/usr/bin/env python3
"""
Test script to verify the voice assistant setup
"""
import sys
import traceback

def test_imports():
    """Test if all required modules can be imported"""
    print("🔍 Testing imports...")
    try:
        import config
        print("  ✓ Config module")
        
        from database.mongodb import setup_mongodb
        print("  ✓ MongoDB module")
        
        from llm.ollama_client import OllamaClient
        print("  ✓ Ollama client")
        
        from utils.knowledge_manager import KnowledgeManager
        print("  ✓ Knowledge manager")
        
        from extractors.document_processor import DocumentProcessor
        print("  ✓ Document processor")
        
        from utils.script_executor import ScriptExecutor
        print("  ✓ Script executor")
        
        print("✅ All imports successful!")
        return True
    except Exception as e:
        print(f"❌ Import failed: {e}")
        traceback.print_exc()
        return False

def test_mongodb():
    """Test MongoDB connection"""
    print("\n🔍 Testing MongoDB connection...")
    try:
        from database.mongodb import setup_mongodb
        result = setup_mongodb()
        if result:
            print("✅ MongoDB connection successful!")
        else:
            print("⚠️  MongoDB connection failed (service may not be running)")
        return result
    except Exception as e:
        print(f"❌ MongoDB test failed: {e}")
        return False

def test_ollama():
    """Test Ollama connection"""
    print("\n🔍 Testing Ollama connection...")
    try:
        import ollama
        models = ollama.list()
        model_count = len(models.get('models', []))
        print(f"✅ Ollama connected! Found {model_count} models")
        
        # List available models
        if model_count > 0:
            print("Available models:")
            for model in models['models'][:3]:  # Show first 3
                print(f"  - {model['name']}")
        return True
    except Exception as e:
        print(f"❌ Ollama test failed: {e}")
        print("   Make sure Ollama is installed and running")
        return False

def test_knowledge_manager():
    """Test knowledge manager initialization"""
    print("\n🔍 Testing Knowledge Manager...")
    try:
        from utils.knowledge_manager import KnowledgeManager
        km = KnowledgeManager()
        result = km.initialize()
        if result:
            print("✅ Knowledge Manager initialized!")
        else:
            print("⚠️  Knowledge Manager initialization failed")
        return result
    except Exception as e:
        print(f"❌ Knowledge Manager test failed: {e}")
        traceback.print_exc()
        return False

def test_directories():
    """Test required directories exist"""
    print("\n🔍 Testing directories...")
    try:
        from config import KNOWLEDGE_BASE_DIR, EMBEDDINGS_DIR, TEMP_DIR
        from pathlib import Path
        
        dirs = [
            ("Knowledge Base", KNOWLEDGE_BASE_DIR),
            ("Embeddings", EMBEDDINGS_DIR),
            ("Temp", TEMP_DIR)
        ]
        
        all_good = True
        for name, path in dirs:
            if Path(path).exists():
                print(f"  ✓ {name} directory: {path}")
            else:
                print(f"  ❌ {name} directory missing: {path}")
                all_good = False
        
        if all_good:
            print("✅ All directories exist!")
        return all_good
    except Exception as e:
        print(f"❌ Directory test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🚀 Voice Assistant Setup Test")
    print("=" * 40)
    
    tests = [
        test_imports,
        test_directories,
        test_mongodb,
        test_ollama,
        test_knowledge_manager
    ]
    
    results = []
    for test in tests:
        try:
            result = test()
            results.append(result)
        except Exception as e:
            print(f"❌ Test crashed: {e}")
            results.append(False)
    
    print("\n" + "=" * 40)
    print("📊 Test Summary:")
    passed = sum(results)
    total = len(results)
    print(f"Passed: {passed}/{total}")
    
    if passed == total:
        print("🎉 All tests passed! Your setup is ready!")
        print("\nNext steps:")
        print("1. Start MongoDB if not running")
        print("2. Start Ollama daemon if not running")
        print("3. Run: python main.py")
    else:
        print("⚠️  Some tests failed. Check the output above.")
        
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
