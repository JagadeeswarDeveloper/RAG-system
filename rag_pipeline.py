"""
Main RAG pipeline combining all components
"""
import os
from typing import List, Dict, Optional
from document_loader import DocumentLoader
from chunking import TextChunker
from embedding_manager import VectorStore
from reranker import Reranker
from ollama_client import OllamaClient
from config import EMBEDDING_MODEL
import uuid


class RAGPipeline:
    """Complete RAG pipeline"""
    
    def __init__(self, db_path: str = "chroma_db", 
                 ollama_base_url: str = "http://localhost:11434",
                 ollama_model: str = "mistral",
                 chunk_size: int = 512,
                 chunk_overlap: int = 50,
                 embedding_model: str = None):
        """
        Initialize RAG pipeline
        
        Args:
            db_path: Path to vector database
            ollama_base_url: Ollama server URL
            ollama_model: Model name
            chunk_size: Chunk size for document splitting
            chunk_overlap: Overlap between chunks
            embedding_model: Embedding model to use (default from config)
        """
        if embedding_model is None:
            embedding_model = EMBEDDING_MODEL
        
        self.vector_store = VectorStore(db_path, embedding_model)
        self.ollama_client = OllamaClient(ollama_base_url, ollama_model)
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.document_loader = DocumentLoader()
    
    def ingest_file(self, file_path: str) -> Dict:
        """
        Ingest a single file into the RAG pipeline
        
        Args:
            file_path: Path to the file
        
        Returns:
            Dict with ingestion status and statistics
        """
        try:
            # Load document
            content, file_type = self.document_loader.load_file(file_path)
            filename = os.path.basename(file_path)
            
            if not content.strip():
                return {
                    'success': False,
                    'message': 'File is empty',
                    'filename': filename
                }
            
            # Chunk the document
            chunks = TextChunker.chunk_with_metadata(
                content, 
                filename,
                self.chunk_size,
                self.chunk_overlap
            )
            
            # Add unique IDs
            documents = []
            for chunk in chunks:
                chunk['id'] = str(uuid.uuid4())
                documents.append(chunk)
            
            # Add to vector store
            self.vector_store.add_documents(documents)
            
            return {
                'success': True,
                'message': f'Successfully ingested {filename}',
                'filename': filename,
                'chunks_created': len(chunks),
                'file_type': file_type
            }
        
        except Exception as e:
            return {
                'success': False,
                'message': f'Error ingesting file: {str(e)}',
                'filename': os.path.basename(file_path)
            }
    
    def ingest_directory(self, directory: str) -> Dict:
        """
        Ingest all documents from a directory
        
        Args:
            directory: Path to directory containing documents
        
        Returns:
            Dict with ingestion status and statistics
        """
        results = {
            'total_files': 0,
            'successful': 0,
            'failed': 0,
            'total_chunks': 0,
            'files': []
        }
        
        if not os.path.exists(directory):
            return {'error': f'Directory not found: {directory}'}
        
        for filename in os.listdir(directory):
            file_path = os.path.join(directory, filename)
            if os.path.isfile(file_path):
                result = self.ingest_file(file_path)
                results['files'].append(result)
                results['total_files'] += 1
                
                if result['success']:
                    results['successful'] += 1
                    results['total_chunks'] += result.get('chunks_created', 0)
                else:
                    results['failed'] += 1
        
        return results
    
    def retrieve(self, query: str, top_k: int = 5) -> List[Dict]:
        """
        Retrieve relevant documents using vector similarity
        
        Args:
            query: Query text
            top_k: Number of documents to retrieve
        
        Returns:
            List of retrieved documents
        """
        return self.vector_store.search(query, top_k)
    
    def rerank(self, query: str, documents: List[Dict], 
              method: str = "ensemble", top_k: int = 3) -> List[Dict]:
        """
        Re-rank retrieved documents
        
        Args:
            query: Query text
            documents: Retrieved documents
            method: Re-ranking method ('bm25', 'ensemble', 'diversity')
            top_k: Number of documents to return
        
        Returns:
            Re-ranked documents
        """
        if method == "bm25":
            return Reranker.bm25_rerank(query, documents, top_k)
        elif method == "ensemble":
            return Reranker.ensemble_rerank(query, documents, top_k=top_k)
        elif method == "diversity":
            return Reranker.diversity_rerank(documents, top_k)
        else:
            return documents[:top_k]
    
    def query(self, query: str, 
             retrieval_top_k: int = 10,
             rerank_top_k: int = 3,
             rerank_method: str = "ensemble",
             temperature: float = 0.7) -> Dict:
        """
        Full RAG pipeline: retrieve, rerank, and generate
        
        Args:
            query: User query
            retrieval_top_k: Documents to retrieve initially
            rerank_top_k: Documents to use for generation
            rerank_method: Re-ranking method
            temperature: LLM temperature
        
        Returns:
            Dict with query results and source documents
        """
        # Check Ollama connection
        if not self.ollama_client.check_connection():
            return {
                'error': 'Cannot connect to Ollama server at ' + self.ollama_client.base_url,
                'success': False
            }
        
        # Retrieve
        retrieved = self.retrieve(query, retrieval_top_k)
        
        if not retrieved:
            return {
                'query': query,
                'answer': 'No relevant documents found in the knowledge base.',
                'sources': [],
                'success': True
            }
        
        # Rerank
        reranked = self.rerank(query, retrieved, rerank_method, rerank_top_k)
        
        # Generate
        answer = self.ollama_client.rag_query(
            query, 
            reranked,
            temperature=temperature
        )
        
        # Prepare sources
        sources = [
            {
                'content': doc['content'][:200] + '...',
                'metadata': doc.get('metadata', {}),
                'score': doc.get('ensemble_score', doc.get('score', 0))
            }
            for doc in reranked
        ]
        
        return {
            'query': query,
            'answer': answer,
            'sources': sources,
            'num_retrieved': len(retrieved),
            'num_reranked': len(reranked),
            'success': True
        }
    
    def clear_database(self) -> None:
        """Clear all documents from the vector database"""
        self.vector_store.delete_all()
