import os
import argparse
import logging
from pathlib import Path

from config import BASE_DIR
from database.mongodb import setup_mongodb
from voice.voice_engine import VoiceEngine
from llm.ollama_client import OllamaClient
from extractors.document_processor import DocumentProcessor
from utils.knowledge_manager import KnowledgeManager
from utils.script_executor import ScriptExecutor

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler(BASE_DIR / "assistant.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def setup_environment():
    """Initialize the environment and dependencies"""
    logger.info("Setting up environment...")
    
    # Setup MongoDB connection
    setup_mongodb()
    
    # Initialize knowledge base
    knowledge_manager = KnowledgeManager()
    knowledge_manager.initialize()
    
    return knowledge_manager

def main():
    parser = argparse.ArgumentParser(description="Voice Assistant with Ollama")
    parser.add_argument("--watch", action="store_true", help="Watch knowledge base directory for changes")
    parser.add_argument("--process-dir", type=str, help="Process a directory of documents")
    parser.add_argument("--voice", action="store_true", help="Enable voice mode instead of text chat")
    args = parser.parse_args()
    
    # Setup environment
    knowledge_manager = setup_environment()
    
    # If watch mode is enabled, start watching the knowledge base directory
    if args.watch:
        from utils.file_watcher import start_watching
        start_watching(knowledge_manager)
        return
    
    # If process directory is specified, process all documents in that directory
    if args.process_dir:
        processor = DocumentProcessor()
        dir_path = Path(args.process_dir)
        if dir_path.exists() and dir_path.is_dir():
            processor.process_directory(dir_path, knowledge_manager)
        else:
            logger.error(f"Directory not found: {args.process_dir}")
        return
    
    # Initialize components
    ollama_client = OllamaClient()
    script_executor = ScriptExecutor()

    if args.voice:
        voice_engine = VoiceEngine()
        logger.info("Voice mode enabled. Listening for voice commands...")
        try:
            while True:
                voice_input = voice_engine.listen()

                if not voice_input:
                    continue

                logger.info(f"User said: {voice_input}")
                response = ollama_client.process_query(voice_input, knowledge_manager)
                script_path = script_executor.extract_and_save_script(response)
                voice_engine.speak(response)
                if script_path:
                    result = script_executor.execute_script(script_path)
                    if result:
                        voice_engine.speak(f"Script execution result: {result}")
        except KeyboardInterrupt:
            logger.info("Voice assistant stopped by user.")
        except Exception as e:
            logger.error(f"An error occurred: {str(e)}")
    else:
        logger.info("Text chat mode. Type 'exit' to quit.")
        try:
            while True:
                user_input = input("You: ")

                if user_input.lower() in ["exit", "quit"]:
                    logger.info("Assistant stopped by user.")
                    break

                logger.info(f"User typed: {user_input}")
                response = ollama_client.process_query(user_input, knowledge_manager)
                script_path = script_executor.extract_and_save_script(response)
                print(f"Assistant: {response}")
                if script_path:
                    result = script_executor.execute_script(script_path)
                    if result:
                        print(f"Assistant (script output): {result}")
        except KeyboardInterrupt:
            logger.info("Assistant stopped by user.")
        except Exception as e:
            logger.error(f"An error occurred: {str(e)}")
        
if __name__ == "__main__":
    main()