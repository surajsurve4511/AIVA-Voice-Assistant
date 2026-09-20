import time
import logging
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

from config import KNOWLEDGE_BASE_DIR
from extractors.document_processor import DocumentProcessor

logger = logging.getLogger(__name__)

class KnowledgeBaseHandler(FileSystemEventHandler):
    def __init__(self, knowledge_manager):
        self.knowledge_manager = knowledge_manager
        self.processor = DocumentProcessor()
        self.last_processed = {}
        
    # def on_created(self, event):
    #     if event.is_directory:
    #         return
            
    #     file_path = Path(event.src_path)
    #     logger.info(f"New file detected: {file_path}")
        
    #     # Process file after a short delay to ensure it's fully written
    #     time.sleep(1)
    #     self.process_file(file_path)
    
    def on_created(self, event):
        if event.is_directory:
            return
        path = Path(event.src_path)
        logger.info(f"New file detected: {path}")
        
        # 1) Run the full extraction pipeline
        processor = DocumentProcessor()
        result = processor.process_file(path, knowledge_manager=self.knowledge_manager)
        
        # 2) If extraction succeeded, add to vector store
        if result.get("content"):
            self.knowledge_manager.add_document(result)
        else:
            logger.error(f"Failed to extract content from {path}")
    
    def on_modified(self, event):
        if event.is_directory:
            return
            
        file_path = Path(event.src_path)
        
        # Check if we processed this file recently (within 5 seconds)
        now = time.time()
        if file_path in self.last_processed and now - self.last_processed[file_path] < 5:
            return
            
        logger.info(f"Modified file detected: {file_path}")
        
        # Process file after a short delay to ensure it's fully written
        time.sleep(1)
        self.process_file(file_path)
    
    def process_file(self, file_path):
        try:
            if file_path.exists() and file_path.is_file():
                logger.info(f"Processing file: {file_path}")
                self.processor.process_file(file_path, self.knowledge_manager)
                self.last_processed[file_path] = time.time()
        except Exception as e:
            logger.error(f"Error processing file {file_path}: {str(e)}")

def start_watching(knowledge_manager):
    """Start watching the knowledge base directory for file changes"""
    path = KNOWLEDGE_BASE_DIR
    event_handler = KnowledgeBaseHandler(knowledge_manager)
    observer = Observer()
    observer.schedule(event_handler, path, recursive=True)
    
    logger.info(f"Starting file watcher for directory: {path}")
    observer.start()
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    
    observer.join()