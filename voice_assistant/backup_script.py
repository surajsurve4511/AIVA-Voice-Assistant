#!/usr/bin/env python3
"""
Backup script for Voice Assistant data
"""
import subprocess
import datetime
import shutil
import os
import logging
from pathlib import Path

def setup_logging():
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )

def backup_mongodb():
    """Create MongoDB backup using mongodump"""
    logger = logging.getLogger(__name__)
    backup_dir = Path("backups")
    backup_dir.mkdir(exist_ok=True)
    
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = backup_dir / f"mongodb_backup_{timestamp}"
    
    try:
        # MongoDB backup command
        cmd = [
            "mongodump",
            "--host", "localhost:27017",
            "--db", "voice_assistant",
            "--out", str(backup_path)
        ]
        
        logger.info(f"Starting MongoDB backup to {backup_path}")
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        logger.info(f"MongoDB backup completed successfully: {backup_path}")
        return str(backup_path)
        
    except subprocess.CalledProcessError as e:
        logger.error(f"MongoDB backup failed: {e}")
        logger.error(f"Error output: {e.stderr}")
        return None
    except FileNotFoundError:
        logger.error("mongodump command not found. Please install MongoDB tools.")
        return None

def backup_embeddings():
    """Backup ChromaDB embeddings directory"""
    logger = logging.getLogger(__name__)
    backup_dir = Path("backups")
    backup_dir.mkdir(exist_ok=True)
    
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    embeddings_backup = backup_dir / f"embeddings_backup_{timestamp}"
    
    try:
        if Path("embeddings").exists():
            shutil.copytree("embeddings", embeddings_backup)
            logger.info(f"Embeddings backup completed: {embeddings_backup}")
            return str(embeddings_backup)
        else:
            logger.warning("Embeddings directory not found")
            return None
    except Exception as e:
        logger.error(f"Embeddings backup failed: {e}")
        return None

def backup_knowledge_base():
    """Backup knowledge base directory"""
    logger = logging.getLogger(__name__)
    backup_dir = Path("backups")
    backup_dir.mkdir(exist_ok=True)
    
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    kb_backup = backup_dir / f"knowledge_base_backup_{timestamp}"
    
    try:
        if Path("knowledge_base").exists():
            shutil.copytree("knowledge_base", kb_backup)
            logger.info(f"Knowledge base backup completed: {kb_backup}")
            return str(kb_backup)
        else:
            logger.warning("Knowledge base directory not found")
            return None
    except Exception as e:
        logger.error(f"Knowledge base backup failed: {e}")
        return None

def cleanup_old_backups(days_to_keep=7):
    """Remove backups older than specified days"""
    logger = logging.getLogger(__name__)
    backup_dir = Path("backups")
    
    if not backup_dir.exists():
        return
    
    cutoff_time = datetime.datetime.now() - datetime.timedelta(days=days_to_keep)
    
    for backup_path in backup_dir.iterdir():
        if backup_path.is_dir():
            backup_time = datetime.datetime.fromtimestamp(backup_path.stat().st_mtime)
            if backup_time < cutoff_time:
                try:
                    shutil.rmtree(backup_path)
                    logger.info(f"Removed old backup: {backup_path}")
                except Exception as e:
                    logger.error(f"Failed to remove old backup {backup_path}: {e}")

def main():
    """Run all backup operations"""
    setup_logging()
    logger = logging.getLogger(__name__)
    
    logger.info("Starting backup process...")
    
    # Perform backups
    mongodb_backup = backup_mongodb()
    embeddings_backup = backup_embeddings()
    kb_backup = backup_knowledge_base()
    
    # Cleanup old backups
    cleanup_old_backups()
    
    # Summary
    logger.info("Backup process completed")
    logger.info(f"MongoDB backup: {'✓' if mongodb_backup else '✗'}")
    logger.info(f"Embeddings backup: {'✓' if embeddings_backup else '✗'}")
    logger.info(f"Knowledge base backup: {'✓' if kb_backup else '✗'}")

if __name__ == "__main__":
    main()
