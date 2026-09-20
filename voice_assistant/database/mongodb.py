import logging
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError

from config import MONGODB_URI, MONGODB_DB

logger = logging.getLogger(__name__)

# Global MongoDB client
client = None
db = None

def setup_mongodb():
    """Initialize MongoDB connection"""
    global client, db
    
    try:
        logger.info(f"Connecting to MongoDB at {MONGODB_URI}")
        client = MongoClient(MONGODB_URI, serverSelectionTimeoutMS=5000)
        
        # Check if connection is successful
        client.admin.command('ping')
        
        db = client[MONGODB_DB]
        logger.info(f"Connected to MongoDB database: {MONGODB_DB}")
        
        # Create collections if they don't exist
        if "documents" not in db.list_collection_names():
            db.create_collection("documents")
        
        if "embeddings" not in db.list_collection_names():
            db.create_collection("embeddings")
            
        if "user_data" not in db.list_collection_names():
            db.create_collection("user_data")
            
        if "conversation_history" not in db.list_collection_names():
            db.create_collection("conversation_history")
            
        return True
        
    except (ConnectionFailure, ServerSelectionTimeoutError) as e:
        logger.error(f"Failed to connect to MongoDB: {str(e)}")
        return False

def get_db():
    """Get MongoDB database instance"""
    global db
    if db is None:
        setup_mongodb()
    return db

def save_document_metadata(document_info):
    """Save document metadata to MongoDB"""
    db = get_db()
    if db is not None:
        try:
            result = db.documents.insert_one(document_info)
            logger.info(f"Document metadata saved with ID: {result.inserted_id}")
            return result.inserted_id
        except Exception as e:
            logger.error(f"Error saving document metadata: {str(e)}")
    return None

def save_embedding(embedding_data):
    """Save embedding data to MongoDB"""
    db = get_db()
    if db is not None:
        try:
            result = db.embeddings.insert_one(embedding_data)
            logger.info(f"Embedding saved with ID: {result.inserted_id}")
            return result.inserted_id
        except Exception as e:
            logger.error(f"Error saving embedding: {str(e)}")
    return None

def save_user_data(user_data):
    """Save user-related data to MongoDB"""
    db = get_db()
    if db is not None:
        try:
            result = db.user_data.insert_one(user_data)
            logger.info(f"User data saved with ID: {result.inserted_id}")
            return result.inserted_id
        except Exception as e:
            logger.error(f"Error saving user data: {str(e)}")
    return None

def save_conversation(conversation_data):
    """Save conversation history to MongoDB"""
    db = get_db()
    if db is not None:
        try:
            result = db.conversation_history.insert_one(conversation_data)
            return result.inserted_id
        except Exception as e:
            logger.error(f"Error saving conversation: {str(e)}")
    return None

def get_similar_documents(query_vector, limit=5):
    """Get similar documents based on vector similarity"""
    db = get_db()
    if db is not None:
        try:
            # For demonstration - in a real implementation, you would use a vector database
            # or MongoDB's $vectorSearch operator (requires MongoDB 7.0+)
            # This is a simplified version
            results = list(db.embeddings.find().limit(limit))
            return results
        except Exception as e:
            logger.error(f"Error finding similar documents: {str(e)}")
    return []