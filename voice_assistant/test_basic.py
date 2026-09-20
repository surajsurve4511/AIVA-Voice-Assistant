#!/usr/bin/env python3
"""
Simple test of the voice assistant functionality
"""
import sys
from main import setup_environment
from llm.ollama_client import OllamaClient

def test_basic_query():
    """Test a basic query through the system"""
    print("🚀 Testing Voice Assistant Basic Functionality")
    print("=" * 50)
    
    try:
        # Setup environment
        print("1. Setting up environment...")
        knowledge_manager = setup_environment()
        print("   ✓ Environment setup complete")
        
        # Initialize Ollama client
        print("2. Initializing Ollama client...")
        ollama_client = OllamaClient()
        print("   ✓ Ollama client ready")
        
        # Test a simple query
        print("3. Testing basic query...")
        test_query = "Hello, can you help me with a simple Python script?"
        response = ollama_client.process_query(test_query, knowledge_manager)
        
        print("   ✓ Query processed successfully!")
        print(f"   Query: {test_query}")
        print(f"   Response: {response[:200]}..." if len(response) > 200 else f"   Response: {response}")
        
        print("\n🎉 Basic functionality test PASSED!")
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_basic_query()
    sys.exit(0 if success else 1)
