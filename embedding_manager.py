"""
Module for managing embeddings and vector database operations
"""
import os
import json
import requests
import chromadb
from typing import List, Dict, Tuple
from sentence_transformers import SentenceTransformer


class EmbeddingManager:
    """Handle embeddings using sentence-transformers"""
    
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        """
        Initialize embedding model
        
        Args:
            model_name: Name of sentence-transformer model (default: all-MiniLM-L6-v2)
        """
        self.model_name = model_name
        self.model = SentenceTransformer(model_name)
    
    def embed_text(self, text: str) -> List[float]:
        """Generate embedding for a single text"""
        try:
            embedding = self.model.encode(text, convert_to_numpy=False)
            return embedding.tolist() if hasattr(embedding, 'tolist') else embedding
        except Exception as e:
            print(f"Error embedding text: {e}")
            return []
    
    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for multiple texts"""
        try:
            embeddings = self.model.encode(texts, convert_to_numpy=False)
            return [emb.tolist() if hasattr(emb, 'tolist') else emb for emb in embeddings]
        except Exception as e:
            print(f"Error embedding texts: {e}")
            return []
        return embeddings


class VectorStore:
    """Manage vector database operations using Chroma"""
    
    def __init__(self, db_path: str = "chroma_db", 
                 embedding_model: str = "all-MiniLM-L6-v2"):
        """
        Initialize vector store
        
        Args:
            db_path: Path to store the Chroma database
            embedding_model: Name of embedding model to use
        """
        self.db_path = db_path
        self.embedding_manager = EmbeddingManager(embedding_model)
        
        # Initialize Chroma client with persistent storage
        self.client = chromadb.PersistentClient(path=db_path)
        
        # Create or get collection
        self.collection = self.client.get_or_create_collection(
            name="documents",
            metadata={"hnsw:space": "cosine"}
        )
    
    def add_documents(self, documents: List[Dict]) -> None:
        """
        Add documents to vector store
        
        Args:
            documents: List of dicts with 'id', 'content', and 'metadata'
        """
        ids = []
        contents = []
        metadatas = []
        
        for doc in documents:
            ids.append(doc.get('id', str(len(ids))))
            contents.append(doc['content'])
            metadatas.append(doc.get('metadata', {}))
        
        # Generate embeddings
        embeddings = self.embedding_manager.embed_texts(contents)
        
        # Add to collection
        self.collection.add(
            ids=ids,
            embeddings=embeddings,
            documents=contents,
            metadatas=metadatas
        )
    
    def search(self, query: str, top_k: int = 5) -> List[Dict]:
        """
        Search for similar documents
        
        Args:
            query: Query text
            top_k: Number of results to return
        
        Returns:
            List of retrieved documents with scores
        """
        results = self.collection.query(
            query_texts=[query],
            n_results=top_k
        )
        
        retrieved_docs = []
        if results['ids'] and len(results['ids']) > 0:
            for i, doc_id in enumerate(results['ids'][0]):
                retrieved_docs.append({
                    'id': doc_id,
                    'content': results['documents'][0][i],
                    'metadata': results['metadatas'][0][i] if results['metadatas'] else {},
                    'distance': results['distances'][0][i] if results['distances'] else 0,
                    'score': 1 - results['distances'][0][i] if results['distances'] else 0  # Convert distance to similarity
                })
        
        return retrieved_docs
    
    def delete_all(self) -> None:
        """Delete all documents from collection"""
        try:
            # Delete the collection and recreate it
            self.client.delete_collection(name="documents")
            self.collection = self.client.get_or_create_collection(
                name="documents",
                metadata={"hnsw:space": "cosine"}
            )
        except Exception as e:
            print(f"Error deleting collection: {e}")
    
    def persist(self) -> None:
        """Persist the database to disk (automatic in PersistentClient)"""
        pass  # PersistentClient automatically persists data
