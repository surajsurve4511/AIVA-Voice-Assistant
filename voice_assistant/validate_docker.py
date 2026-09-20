#!/usr/bin/env python3
"""
Docker deployment validation script
"""
import requests
import time
import json

def check_health():
    """Check if the voice assistant is healthy"""
    try:
        response = requests.get('http://localhost:8080/health', timeout=10)
        if response.status_code == 200:
            data = response.json()
            print("✅ Health Check Passed!")
            print(f"   Status: {data['status']}")
            print(f"   MongoDB: {data['services']['mongodb']}")
            print(f"   Ollama: {data['services']['ollama']}")
            return True
        else:
            print(f"❌ Health check failed with status: {response.status_code}")
            return False
    except requests.RequestException as e:
        print(f"❌ Health check failed: {str(e)}")
        return False

def check_stats():
    """Check basic statistics"""
    try:
        response = requests.get('http://localhost:8080/stats', timeout=10)
        if response.status_code == 200:
            data = response.json()
            print("📊 Statistics:")
            print(f"   Documents: {data.get('documents', 0)}")
            print(f"   Embeddings: {data.get('embeddings', 0)}")
            print(f"   Version: {data.get('version', 'unknown')}")
            return True
        else:
            print(f"⚠️  Stats endpoint returned: {response.status_code}")
            return False
    except requests.RequestException as e:
        print(f"⚠️  Stats check failed: {str(e)}")
        return False

def main():
    print("🐳 Docker Deployment Validation")
    print("=" * 40)
    
    print("\n🔍 Checking services...")
    
    # Wait for services to be ready
    max_retries = 30
    for i in range(max_retries):
        if check_health():
            break
        print(f"⏳ Waiting for services to start... ({i+1}/{max_retries})")
        time.sleep(2)
    else:
        print("❌ Services did not start within expected time")
        return False
    
    print("\n📈 Checking additional endpoints...")
    check_stats()
    
    print("\n🎉 Docker deployment is working correctly!")
    print("\n🌐 Available endpoints:")
    print("   Health: http://localhost:8080/health")
    print("   Stats:  http://localhost:8080/stats")
    
    print("\n💡 Next steps:")
    print("   1. Add documents to ./knowledge_base/ directory")
    print("   2. They will be automatically processed")
    print("   3. Chat with your assistant!")
    
    return True

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
