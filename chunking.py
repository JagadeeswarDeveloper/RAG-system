"""
Module for text chunking with various strategies
"""
from typing import List, Dict
import re


class TextChunker:
    """Text chunking with overlap support"""
    
    @staticmethod
    def chunk_by_size(text: str, chunk_size: int = 512, overlap: int = 50) -> List[str]:
        """
        Split text into chunks of specified size with overlap
        
        Args:
            text: Text to chunk
            chunk_size: Size of each chunk in characters
            overlap: Number of overlapping characters between chunks
        
        Returns:
            List of text chunks
        """
        if not text:
            return []
        
        chunks = []
        start = 0
        
        while start < len(text):
            end = start + chunk_size
            chunk = text[start:end]
            
            # Find the last complete sentence/word
            if end < len(text):
                # Try to break at sentence boundary
                last_period = chunk.rfind('.')
                last_newline = chunk.rfind('\n')
                last_space = chunk.rfind(' ')
                
                break_point = max(last_period, last_newline)
                if break_point > chunk_size // 2:  # Only if break point is reasonable
                    chunk = chunk[:break_point + 1]
                    end = start + len(chunk)
                else:
                    chunk = chunk[:last_space] if last_space > 0 else chunk
                    end = start + len(chunk)
            
            if chunk.strip():
                chunks.append(chunk.strip())
            
            # Move start position with overlap
            start = end - overlap
        
        return chunks
    
    @staticmethod
    def chunk_by_sentences(text: str, sentences_per_chunk: int = 3) -> List[str]:
        """
        Split text into chunks based on sentences
        
        Args:
            text: Text to chunk
            sentences_per_chunk: Number of sentences per chunk
        
        Returns:
            List of text chunks
        """
        # Split by sentence-ending punctuation
        sentences = re.split(r'(?<=[.!?])\s+', text)
        sentences = [s.strip() for s in sentences if s.strip()]
        
        chunks = []
        for i in range(0, len(sentences), sentences_per_chunk):
            chunk = ' '.join(sentences[i:i + sentences_per_chunk])
            if chunk.strip():
                chunks.append(chunk.strip())
        
        return chunks
    
    @staticmethod
    def chunk_with_metadata(text: str, filename: str, chunk_size: int = 512, 
                           overlap: int = 50) -> List[Dict]:
        """
        Chunk text and attach metadata
        
        Args:
            text: Text to chunk
            filename: Source filename
            chunk_size: Size of each chunk
            overlap: Overlap between chunks
        
        Returns:
            List of dicts with 'content' and 'metadata'
        """
        chunks = TextChunker.chunk_by_size(text, chunk_size, overlap)
        
        return [
            {
                'content': chunk,
                'metadata': {
                    'source': filename,
                    'chunk_index': i,
                    'total_chunks': len(chunks)
                }
            }
            for i, chunk in enumerate(chunks)
        ]
