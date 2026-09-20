import os
import logging
import json
from pathlib import Path
from typing import Dict, Any, List, Optional
from datetime import datetime
import shutil

#from sentence_transformers import SentenceTransformer
import ollama 
import numpy as np
import chromadb
from chromadb.config import Settings

from config import KNOWLEDGE_BASE_DIR, EMBEDDINGS_DIR
from database.mongodb import save_embedding

logger = logging.getLogger(__name__)

class ChunkStrategy:
    """Strategies for chunking documents"""
    
    @staticmethod
    def chunk_by_paragraph(text, min_length=50, max_length=1000):
        """Split text into paragraphs"""
        paragraphs = text.split("\n\n")
        chunks = []
        
        current_chunk = ""
        
        for para in paragraphs:
            para = para.strip()
            if not para:
                continue
                
            # If adding this paragraph would exceed max_length, store current chunk and start new one
            if len(current_chunk) + len(para) > max_length and len(current_chunk) >= min_length:
                chunks.append(current_chunk)
                current_chunk = para
            else:
                if current_chunk:
                    current_chunk += "\n\n" + para
                else:
                    current_chunk = para
        
        # Add the last chunk if it's not empty
        if current_chunk:
            chunks.append(current_chunk)
            
        return chunks
    
    @staticmethod
    def chunk_by_sentences(text, min_length=50, max_length=1000):
        """Split text into sentence groups"""
        import re
        
        # Simple sentence splitting (improve this for production)
        sentences = re.split(r'(?<=[.!?])\s+', text)
        chunks = []
        
        current_chunk = ""
        
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue
                
            # If adding this sentence would exceed max_length, store current chunk and start new one
            if len(current_chunk) + len(sentence) > max_length and len(current_chunk) >= min_length:
                chunks.append(current_chunk)
                current_chunk = sentence
            else:
                if current_chunk:
                    current_chunk += " " + sentence
                else:
                    current_chunk = sentence
        
        # Add the last chunk if it's not empty
        if current_chunk:
            chunks.append(current_chunk)
            
        return chunks
    
    @staticmethod
    def chunk_code(code, min_length=50, max_length=1500):
        """Split code into logical chunks"""
        import re
        
        # Split by function or class definitions
        patterns = [
            r'(def\s+\w+\s*\([^)]*\)\s*:.*?)(?=\n\s*def\s+|$)',  # Python functions
            r'(class\s+\w+.*?:.*?)(?=\n\s*class\s+|$)',  # Python classes
            r'(\w+\s+\w+\s*\([^)]*\)\s*\{.*?\})(?=\s*\w+\s+\w+\s*\(|$)',  # C-style functions
            r'(class\s+\w+.*?\{.*?\})(?=\s*class\s+|$)',  # C-style classes
        ]
        
        chunks = []
        remainder = code
        
        # Try to extract logical chunks using patterns
        for pattern in patterns:
            matches = list(re.finditer(pattern, remainder, re.DOTALL))
            if matches:
                for match in matches:
                    chunk = match.group(1)
                    if min_length <= len(chunk) <= max_length:
                        chunks.append(chunk)
                    elif len(chunk) > max_length:
                        # If chunk is too large, split it further by lines
                        sub_chunks = ChunkStrategy.chunk_by_lines(chunk, min_length, max_length)
                        chunks.extend(sub_chunks)
                
                # Remove processed chunks from remainder
                for match in matches:
                    remainder = remainder.replace(match.group(1), "")
        
        # Process any remaining text
        if remainder and len(remainder.strip()) >= min_length:
            # Split remaining text by lines
            sub_chunks = ChunkStrategy.chunk_by_lines(remainder, min_length, max_length)
            chunks.extend(sub_chunks)
        
        return chunks
    
    @staticmethod
    def chunk_by_lines(text, min_length=50, max_length=1000):
        """Split text into chunks by lines"""
        lines = text.split('\n')
        chunks = []
        
        current_chunk = ""
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
                
            # If adding this line would exceed max_length, store current chunk and start new one
            if len(current_chunk) + len(line) > max_length and len(current_chunk) >= min_length:
                chunks.append(current_chunk)
                current_chunk = line
            else:
                if current_chunk:
                    current_chunk += "\n" + line
                else:
                    current_chunk = line
        
        # Add the last chunk if it's not empty
        if current_chunk and len(current_chunk) >= min_length:
            chunks.append(current_chunk)
            
        return chunks

class KnowledgeManager:
    def __init__(self):
        """Initialize knowledge manager with vector database"""
        self.model = None
        self.chroma_client = None
        self.collection = None
        
        # Create necessary directories
        os.makedirs(KNOWLEDGE_BASE_DIR, exist_ok=True)
        os.makedirs(EMBEDDINGS_DIR, exist_ok=True)
        
        logger.info("Knowledge manager initialized")
    
    def initialize(self):
        """Initialize embedding model and vector database"""
        try:
            # Initialize sentence transformer model
            #self.model = SentenceTransformer('all-MiniLM-L6-v2')
            #logger.info("Embedding model loaded")
            
            # ← Use Ollama’s local nomic-embed-text instead
            self.model_name = "nomic-embed-text:latest"
            # pull it once (no-op if already present)
            ollama.pull(self.model_name)      # :contentReference[oaicite:0]{index=0}
            logger.info(f"Ollama model '{self.model_name}' is ready")

            # Initialize ChromaDB
            self.chroma_client = chromadb.PersistentClient(
                path=str(EMBEDDINGS_DIR),
                settings=Settings(allow_reset=True)
            )
            
            # Get or create collection
            try:
                self.collection = self.chroma_client.get_collection("knowledge_base")
                logger.info("Retrieved existing ChromaDB collection")
            except:
                self.collection = self.chroma_client.create_collection("knowledge_base")
                logger.info("Created new ChromaDB collection")
                
            return True
        except Exception as e:
            logger.error(f"Error initializing knowledge manager: {str(e)}")
            return False
    
    def add_document(self, document_data):
        """Add a document to the knowledge base"""
        try:
            if not self.model or not self.collection:
                if not self.initialize():
                    return False
            
            content = document_data.get("content", "")
            file_path = document_data.get("file_path", "")
            file_type = document_data.get("file_type", "")
            
            if not content or len(content.strip()) == 0:
                logger.warning(f"No content to add from {file_path}")
                return False
            
            # Choose chunking strategy based on file type
            if file_type in ["py", "js", "java", "cpp", "c", "h"]:
                chunks = ChunkStrategy.chunk_code(content)
            else:
                chunks = ChunkStrategy.chunk_by_paragraph(content)
            
            # Generate embeddings and add to vector DB
            for i, chunk in enumerate(chunks):
                # Generate unique ID
                chunk_id = f"{Path(file_path).stem}_{i}_{datetime.now().strftime('%Y%m%d%H%M%S')}"
                
                # Generate embedding
                #embedding = self.model.encode(chunk)
                # Generate embedding via Ollama
                resp = ollama.embeddings(
                    model=self.model_name,
                    prompt=chunk
                )                                 # :contentReference[oaicite:1]{index=1}
                embedding = resp["embedding"]

                # Add to ChromaDB
                self.collection.add(
                    documents=[chunk],
                    embeddings=[embedding],
                    metadatas=[{
                        "source": file_path,
                        "chunk_id": i,
                        "file_type": file_type
                    }],
                    ids=[chunk_id]
                )
                
                # Save to MongoDB for backup
                embedding_data = {
                    "chunk_id": chunk_id,
                    "source": file_path,
                    "chunk_index": i,
                    "content": chunk,
                    "embedding": embedding,
                    "file_type": file_type,
                    "created_at": datetime.now()
                }
                save_embedding(embedding_data)
                
            logger.info(f"Added {len(chunks)} chunks from {file_path} to knowledge base")
            return True
            
        except Exception as e:
            logger.error(f"Error adding document to knowledge base: {str(e)}")
            return False
    
    def query(self, query_text, top_k=5, filename_hint: str = None):
        """Query the knowledge base for relevant documents.
        If filename_hint is provided, prioritize and, if needed, fall back to results from that file.
        """
        try:
            if not self.model or not self.collection:
                if not self.initialize():
                    return []
            
            # Generate embedding for query
            #query_embedding = self.model.encode(query_text)
            # Generate embedding via Ollama
            # Generate embedding for query via Ollama
            resp = ollama.embeddings(
                model=self.model_name,
                prompt=query_text
            )                                     # :contentReference[oaicite:2]{index=2}
            query_embedding = resp["embedding"]
            
            # Query ChromaDB
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=max(top_k, 8)
            )
            
            # Format results
            formatted_results = []
            if results and len(results["documents"]) > 0:
                for i, doc in enumerate(results["documents"][0]):
                    formatted_results.append({
                        "content": doc,
                        "source": results["metadatas"][0][i]["source"],
                        "chunk_id": results["metadatas"][0][i]["chunk_id"],
                        "distance": results["distances"][0][i] if "distances" in results else None
                    })

            # If a filename hint is provided, try to prefer/require that file
            if filename_hint:
                filename_hint_l = filename_hint.lower()
                from_hint = [r for r in formatted_results if filename_hint_l in str(r.get("source", "")).lower()]
                if from_hint:
                    # Keep only the top_k from the hinted file
                    formatted_results = from_hint[:top_k]
                else:
                    # Second attempt: expand query and then filter
                    results2 = self.collection.query(
                        query_embeddings=[query_embedding],
                        n_results=25
                    )
                    expanded = []
                    if results2 and len(results2["documents"]) > 0:
                        for i, doc in enumerate(results2["documents"][0]):
                            expanded.append({
                                "content": doc,
                                "source": results2["metadatas"][0][i]["source"],
                                "chunk_id": results2["metadatas"][0][i]["chunk_id"],
                                "distance": results2["distances"][0][i] if "distances" in results2 else None
                            })
                    from_hint2 = [r for r in expanded if filename_hint_l in str(r.get("source", "")).lower()]
                    if from_hint2:
                        formatted_results = from_hint2[:top_k]
            
            return formatted_results
            
        except Exception as e:
            logger.error(f"Error querying knowledge base: {str(e)}")
            return []
    
    def clear_knowledge_base(self):
        """Clear the knowledge base"""
        try:
            if self.chroma_client:
                self.chroma_client.reset()
                logger.info("Knowledge base cleared")
            
            # Reinitialize
            self.initialize()
            return True
        except Exception as e:
            logger.error(f"Error clearing knowledge base: {str(e)}")
            return False