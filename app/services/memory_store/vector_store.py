# app/services/memory_store/vector_store.py
from typing import List, Dict
import math
import json
from pathlib import Path

class VectorMemoryStore:
    """Vector store for similarity search operations."""
    
    def __init__(self, path: str = "storage/vector_store/vectors.json"):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.vectors = self._load()

    def _load(self):
        if self.path.exists():
            return json.loads(self.path.read_text())
        return []

    def _save(self):
        self.path.write_text(json.dumps(self.vectors, indent=2))

    def add_vector(self, vector_id: str, vector: List[float], metadata: Dict = None):
        """Add a vector with optional metadata to the store."""
        self.vectors.append({
            'id': vector_id,
            'vector': vector,
            'metadata': metadata or {}
        })
        self._save()

    def get_similar_vectors(self, query_vector: List[float], top_k: int = 5) -> List[Dict]:
        """Find the most similar vectors to the query vector."""
        similarities = []
        for item in self.vectors:
            similarity = self._cosine_similarity(query_vector, item['vector'])
            similarities.append({
                'id': item['id'],
                'similarity': similarity,
                'metadata': item['metadata']
            })
        
        # Sort by similarity in descending order
        similarities.sort(key=lambda x: x['similarity'], reverse=True)
        return similarities[:top_k]

    @staticmethod
    def _cosine_similarity(vec1: List[float], vec2: List[float]) -> float:
        """Calculate cosine similarity between two vectors."""
        if len(vec1) != len(vec2):
            raise ValueError("Vectors must have the same length")
        
        dot_product = sum(x * y for x, y in zip(vec1, vec2))
        norm1 = math.sqrt(sum(x * x for x in vec1))
        norm2 = math.sqrt(sum(y * y for y in vec2))
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
            
        return dot_product / (norm1 * norm2)

    def clear(self):
        """Clear all vectors from the store."""
        self.vectors = []
        self._save()