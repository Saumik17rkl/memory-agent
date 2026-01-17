import os
from typing import Optional
from pymongo import MongoClient, server_api
from pymongo.database import Database
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class MongoDBConfig:
    """MongoDB configuration and connection manager."""
    
    def __init__(self):
        # Get connection URL from environment or use default
        self.connection_url = os.getenv("MONGODB_URI", "mongodb://localhost:27017/")
        self.database_name = os.getenv("MONGODB_DB", "memory_agent")
        self.client: Optional[MongoClient] = None
        self.db: Optional[Database] = None
    
    def get_database(self) -> Database:
        """
        Get the database instance, establishing a connection if necessary.
        
        Returns:
            Database: The MongoDB database instance
        """
        if self.db is None:
            self.connect()
        return self.db
    
    def connect(self) -> None:
        """Establish connection to MongoDB."""
        try:
            # For MongoDB Atlas (connection string starts with mongodb+srv://)
            if self.connection_url.startswith('mongodb+srv://'):
                self.client = MongoClient(
                    self.connection_url,
                    server_api=server_api.ServerApi('1'),
                    serverSelectionTimeoutMS=5000
                )
            else:
                # For local MongoDB
                self.client = MongoClient(
                    self.connection_url,
                    serverSelectionTimeoutMS=5000
                )
            
            # Test the connection
            self.client.admin.command('ping')
            self.db = self.client[self.database_name]
            print("✅ Successfully connected to MongoDB!")
            
        except Exception as e:
            print(f"❌ Failed to connect to MongoDB: {e}")
            raise
    
    def close(self) -> None:
        """Close the MongoDB connection."""
        if self.client:
            self.client.close()
            self.client = None
            self.db = None

# Create a singleton instance
mongo_config = MongoDBConfig()

# For backward compatibility
get_database = mongo_config.get_database

def close_database() -> None:
    """Close the database connection."""
    mongo_config.close()