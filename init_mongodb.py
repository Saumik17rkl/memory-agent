from pymongo import MongoClient
from pymongo import TEXT
from app.config.database import get_database

def create_indexes():
    try:
        db = get_database()
        
        # Create text index for search
        db.memories.create_index([
            ("content", TEXT),
            ("parsed_problem.problem_text", TEXT),
            ("parsed_problem.topic", TEXT)
        ], name="search_text_index")
        
        # Create single field indexes
        db.memories.create_index("memory_id", unique=True)
        db.memories.create_index("confidence")
        db.memories.create_index("parsed_problem.topic")
        db.memories.create_index("created_at")
        
        print("✅ MongoDB indexes created successfully")
        return True
        
    except Exception as e:
        print(f"❌ Error creating indexes: {str(e)}")
        return False

if __name__ == "__main__":
    create_indexes()