#!/usr/bin/env python3
"""
Production startup script with health monitoring
"""
import logging
import threading
import time
import os
from pathlib import Path
from flask import Flask, jsonify

# Import your application modules
from main import main as run_main_app

# Setup logging for production
def setup_production_logging():
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_dir / 'voice_assistant.log'),
            logging.StreamHandler()
        ]
    )

# Health check web server
app = Flask(__name__)

@app.route('/health')
def health_check():
    """Health check endpoint for load balancers"""
    try:
        # Check MongoDB connection
        from database.mongodb import get_db
        db = get_db()
        if db is not None:
            db.command('ping')
            mongo_status = 'ok'
        else:
            mongo_status = 'disconnected'
        
        # Check Ollama connection
        try:
            import ollama
            ollama.list()
            ollama_status = 'ok'
        except:
            ollama_status = 'disconnected'
        
        overall_status = 'healthy' if mongo_status == 'ok' and ollama_status == 'ok' else 'degraded'
        
        return jsonify({
            'status': overall_status,
            'timestamp': time.time(),
            'services': {
                'mongodb': mongo_status,
                'ollama': ollama_status
            }
        }), 200 if overall_status == 'healthy' else 503
        
    except Exception as e:
        return jsonify({
            'status': 'unhealthy',
            'error': str(e),
            'timestamp': time.time()
        }), 503

@app.route('/stats')
def stats():
    """Basic statistics endpoint"""
    try:
        from database.mongodb import get_db
        db = get_db()
        
        # Get document counts
        doc_count = db.documents.count_documents({}) if db else 0
        embedding_count = db.embeddings.count_documents({}) if db else 0
        
        return jsonify({
            'documents': doc_count,
            'embeddings': embedding_count,
            'uptime': time.time(),
            'version': '1.0.0'
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def start_health_server():
    """Start the health check web server"""
    port = int(os.getenv('HEALTH_PORT', 8080))
    app.run(host='0.0.0.0', port=port, debug=False, use_reloader=False)

def main():
    """Main production startup function"""
    # Setup logging
    setup_production_logging()
    logger = logging.getLogger(__name__)
    
    logger.info("Starting Voice Assistant in production mode")
    
    # Start health check server in background
    health_thread = threading.Thread(target=start_health_server, daemon=True)
    health_thread.start()
    logger.info("Health check server started on port 8080")
    
    # Small delay to ensure health server starts
    time.sleep(2)
    
    # Start the main application
    try:
        logger.info("Starting main application...")
        run_main_app()
    except KeyboardInterrupt:
        logger.info("Application stopped by user")
    except Exception as e:
        logger.error(f"Application error: {str(e)}")
        raise

if __name__ == "__main__":
    main()
